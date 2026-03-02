import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from '/vite.svg'
import './App.css'
import {askQuestion} from "./api/api.jsx";

function App() {
    const [question, setQuestion] = useState("");
    const [answer, setAnswer] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        try {
            const response = await askQuestion({
                question: question,
            });
            console.log(response);
            setAnswer(response.data.answer);
        } catch (error) {
            console.error("Error calling backend:", error);
            setAnswer("Error connecting to backend");
        }

        setLoading(false);
    };

  return (
      <div className="container">
          <h2>Ask a Question</h2>

          <form className="form" onSubmit={handleSubmit}>
              <input
                  className="input"
                  type="text"
                  placeholder="Type your question..."
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  required
              />

              <button className="button" type="submit">
                  Submit
              </button>
          </form>
          {answer && (
              <div className="card">
                  {loading ? (
                      <p>Loading...</p>
                  ) : (
                      <div className="answer-content">
                          {answer
                              .split("\n")
                              .filter((line) => /^\s*\d+\./.test(line)) // keep only numbered lines
                              .map((item, index) => {
                                  const cleanedItem = item.replace(/^\s*\d+\.\s*/, "");

                                  return (
                                      <div key={index} className="destination-card">
                                          {cleanedItem}
                                      </div>
                                  );
                              })}
                      </div>
                  )}
              </div>
          )}
      </div>
  )
}

export default App
