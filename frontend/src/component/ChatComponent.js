import axios from "axios";
import { useState } from "react";

export default function ChatComponent() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);

  const sendQuestion = async () => {
    if (!question.trim()) return;

    // Thêm tin nhắn người dùng
    setMessages((prev) => [...prev, { sender: "user", text: question }]);

    try {
      const res = await axios.post("http://localhost:8000/ask", {
        question: question,
      });

      // Thêm câu trả lời AI
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: res.data.answer },
      ]);
    } catch (error) {
      console.error("ERROR:", error);

      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: "Lỗi kết nối backend." },
      ]);
    }

    setQuestion("");
  };

  return (
    <div style={{ width: 400, margin: "0 auto", paddingTop: 40 }}>
      <h2>RAG + Gemini Demo</h2>

      <div
        style={{
          border: "1px solid #ccc",
          padding: 10,
          height: 300,
          overflowY: "auto",
          marginBottom: 10,
        }}
      >
        {messages.map((m, i) => (
          <div key={i} style={{ marginBottom: 8 }}>
            <strong>{m.sender === "user" ? "You" : "AI"}:</strong> {m.text}
          </div>
        ))}
      </div>

      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask something..."
        style={{ width: "80%" }}
      />
      <button onClick={sendQuestion}>Send</button>
    </div>
  );
}
