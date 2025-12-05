import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],           
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#RAG FUNCTION
def rag_search(query: str):
    """Search trong file data.txt"""

    print("=== CHECK: BẮT ĐẦU ĐỌC FILE data.txt ===")

    file_path = "data/data.txt"
    print("Đang mở file:", file_path)

    # kiểm tra file tồn tại hay không
    import os
    if not os.path.exists(file_path):
        print("FILE KHÔNG TỒN TẠI:", file_path)
        return "Backend không tìm thấy file data.txt"

    # đọc file
    with open(file_path, "r", encoding="utf-8") as f:
        data = f.read()

    print("=== NỘI DUNG FILE ===")
    print(data)
    print("=== HẾT NỘI DUNG FILE ===")

    # Search đơn giản ----- RAG demo chỉ tìm kiếm theo keyword
    sentences = data.split(".")
    matches = [s.strip() 
               for s in sentences 
               if query.lower() in s.lower() 
               or any(word in s.lower() for word in query.lower().split())]
    context = ". ".join(matches)

    print("=== CHECK: KẾT QUẢ TÌM KIẾM ===")
    print(context if context else "Không có match")

    return context if context else "Không tìm thấy thông tin liên quan trong dữ liệu."

# REQUEST BODY
class AskBody(BaseModel):
    question: str

# GEMINI CALL
def ask_gemini(question: str, context: str):
    prompt = f"""
    Bạn là AI hỗ trợ. 
    Đây là dữ liệu tìm được từ RAG:
    {context}

    Câu hỏi của user: {question}

    Hãy trả lời ngắn gọn, rõ ràng dựa trên dữ liệu trên. Nếu dữ liệu không đủ, hãy nói ‘không có trong dữ liệu/không đủ dữ liệu’.
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

# ENDPOINT
@app.post("/ask")
async def ask(body: AskBody):
    question = body.question

    context = rag_search(question)
    answer = ask_gemini(question, context)

    return {
        "context": context,
        "answer": answer
    }
