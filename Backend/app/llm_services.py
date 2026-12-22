from app import db
from app.models import Message, Chat_Session
from app.clients import local_client, cloud_client
from app.doc_services import embed_text
from app.cosine_relevancy_math import relevant_chunks
import traceback


SUMMARY_TRIGGER_COUNT = 20

KEEP_RECENT_COUNT = 10

SYSTEM_PROMPT = (
    "You are DocGossip, a helpful assistant to help with document analysis and comprehension"
)

def make_response(success: bool, message: str, **kwargs) -> dict:
    response = {
        "success": success,
        "message": message
    }
    response.update(kwargs)
    return response

def build_summary_prompt(existing_summary: str | None, transcript: str) -> str:
    return f"""Update the conversation memory using the new lines below. Keep the output under 250 words and follow this exact format:

- **User Goal:** What the user is trying to accomplish.
- **Key Facts & Document Details:** Specific names, numbers, dates, quotes, or findings established so far.
- **Decisions & Answers Given:** Conclusions reached or solutions already provided.
- **Open Questions / Next Steps:** Unresolved items or what the user is working on next.

Existing Memory:
{existing_summary or "None"}

New Conversation Lines:
{transcript}
"""

def update_rolling_summary(chat):
    unsummarized = (
        Message.query.filter(Message.chat_id == chat.id, Message.id > (chat.last_summarized_msg_id or 0)).order_by(Message.id.asc()).all()
    )

    if len(unsummarized) <= SUMMARY_TRIGGER_COUNT:
        return

    to_summarize = unsummarized[:-KEEP_RECENT_COUNT]
    transcript = "\n".join(
        f"{'assistant' if m.is_ai else 'user'}: {m.text_body}" for m in to_summarize
    )

    prompt = build_summary_prompt(chat.summary, transcript)

    res = cloud_client.chat.completions.create(
        model="gemini-helium",
        messages=[
            {"role": "system", "content": "You summarize chat histories accurately and concisely"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    summary_text = (res.choices[0].message.content or "").strip()
    if summary_text:
        chat.summary = summary_text
        chat.last_summarized_msg_id = to_summarize[-1].id
        db.session.commit()

def get_local_llm_response(chat_id, text_body):
    chat = db.session.get(Chat_Session, chat_id)
    if not chat:
        return make_response(False, "Couldn't find the chat session")

    query_text = (text_body or "").strip()
    if not query_text:
        return make_response(False, "Message cannot be empty")
    
    user_message = Message(
        chat_id = chat_id,
        text_body = text_body,
        is_ai = False
    )


    try:
        user_msg_embed = embed_text([query_text], is_query=True)[0] if query_text else None
        most_relevant_chunks = (relevant_chunks(chat_id=chat_id, query_embedding=user_msg_embed) if user_msg_embed else [])

        system_content = SYSTEM_PROMPT
        if chat.summary: 
            system_content += f"\n\nConversation Memory Summary:\n{chat.summary}"

        if most_relevant_chunks:
            context_parts = []
            for idx, chunk in enumerate(most_relevant_chunks, start=1):
                chunk_text = chunk.text if hasattr(chunk, "text") else chunk["text"]
                chunk_idx = getattr(chunk, "chunk_index", idx)
                context_parts.append(f"[Chunk {chunk_idx}] \n{chunk_text}")

            context_block = "\n\n---\n\n".join(context_parts)
            system_content += (
                "\n\n This is a snippet from the document uploaded by the user. Relevant Document Context (use this to answer when applicable; "
                "if the answer isn't in the context, say so clearly):\n"
                f"{context_block}"
            )

        recent_messages = (
            Message.query.filter(Message.chat_id == chat_id, Message.id > (chat.last_summarized_msg_id or 0)).order_by(Message.id.asc()).all()
        )

        messages = [{"role": "system", "content": system_content}]

        for msg in recent_messages:
            messages.append({
                "role": "assistant" if msg.is_ai else "user",
                "content": msg.text_body
            })

        messages.append({"role": "user", "content": text_body})

        response = cloud_client.chat.completions.create(
            model="gemini-helium",
            messages=messages,
            temperature=0.5
        )

        llm_text = (response.choices[0].message.content or "").strip()
        if not llm_text:
            return make_response(
            False,
            "Local LLM returned an empty response",
            error_detail="Sorry! Couldn't get a valid response from the Local LLM.",
    )

        llm_message = Message(
            chat_id = chat_id,
            text_body = llm_text,
            is_ai = True
        )

        db.session.add(user_message)
        db.session.add(llm_message)

        db.session.commit()

        db.session.refresh(user_message)
        db.session.refresh(llm_message)

        try:
            update_rolling_summary(chat)
        except Exception as e:
            db.session.rollback()
            print(f"Rolling summary update skipped: {e}")

        return make_response(True, "Response created and saved", llm_message = llm_message.to_dict(), user_message = user_message.to_dict())

    except Exception as e:
        db.session.rollback()
        traceback.print_exc()
        return make_response(False, f"Error while connecting or fetching response from local LLM : {e}", error_detail=traceback.print_exc())


# if __name__ == "__main__":
#     user_input = input("Enter your test question:- ")
#     while user_input != "byebye":
#         ai_response = get_local_llm_response(user_input)
#         print(f"AI Response \n {ai_response}")
#         user_input = input("Enter your next question:- ")