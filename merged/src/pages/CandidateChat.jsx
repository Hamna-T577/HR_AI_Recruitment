import React, { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import "../styles/candidateChat.css";

export default function CandidateChat() {
    const API_URL = "http://localhost:8000";
    const navigate = useNavigate();

    const messagesEndRef = useRef(null);

    const fileInputRef = useRef(null);

    const [currentSessionId, setCurrentSessionId] = useState(null);

    const [messages, setMessages] = useState([]);

    const [message, setMessage] = useState("");

    const [loading, setLoading] = useState(false);

    const [showUpload, setShowUpload] = useState(false);

    const [selectedFile, setSelectedFile] = useState(null);

    const [typing, setTyping] = useState(false);

    const [suggestions, setSuggestions] = useState([]);

    const [welcomeTitle, setWelcomeTitle] =
        useState("AI Recruitment Assistant");

    const JD_SUGGESTIONS = [

        "💰 Salary",

        "📋 Responsibilities",

        "🧠 Required Skills",

        "📍 Location",

        "🎁 Benefits",

        "✅ Apply Now"

    ];

    //-------------------------------------
    // Auto Scroll
    //-------------------------------------

    useEffect(() => {

        messagesEndRef.current?.scrollIntoView({

            behavior: "smooth"

        });

    }, [messages, typing]);



    //-------------------------------------
    // Add User Message
    //-------------------------------------

    const appendUserMessage = (text) => {

        setMessages((prev) => [

            ...prev,

            {

                role: "user",

                content: text

            }

        ]);

    };



    //-------------------------------------
    // Add Bot Message
    //-------------------------------------

    const appendBotMessage = (text) => {

        setMessages((prev) => [

            ...prev,

            {

                role: "bot",

                content: text

            }

        ]);

    };



    //-------------------------------------
    // Suggestion Buttons
    //-------------------------------------

    const suggestionsForBotMessage = (

        text,

        upload

    ) => {

        if (upload)

            return ["📎 Upload my resume"];



        if (!text)

            return [];



        const lower = text.toLowerCase();



        if (

            /question\s+\d+\s+of\s+\d+/i.test(text)

        )

            return [];



        if (

            lower.includes(

                "application has been submitted"

            ) ||

            lower.includes(

                "application is now complete"

            ) ||

            lower.includes("already applied") ||

            lower.includes("not qualified")

        )

            return [];



        return JD_SUGGESTIONS;

    };



    //-------------------------------------
    // Greeting API
    //-------------------------------------

    useEffect(() => {

        loadGreeting();

    }, []);




    async function loadGreeting() {

        try {

            const response = await fetch(

                `${API_URL}/candidate/chat/greeting`,
                 {
                        credentials: "include",
                    }

            );
            
            const data = await response.json();

            

            if (data.redirect) {

                navigate(data.redirect);

                return;

            }



            if (data.session_id)

                setCurrentSessionId(

                    data.session_id

                );



            if (

                data.history &&

                data.history.length > 0

            ) {

                const history = [];



                data.history.forEach((msg) => {

                    history.push({

                        role: msg.role,

                        content: msg.content,

                    });

                });



                setMessages(history);



                const lastBot =

                    [...history]

                        .reverse()

                        .find(

                            (m) =>

                                m.role === "bot"

                        );



                setSuggestions(

                    suggestionsForBotMessage(

                        lastBot?.content,

                        data.show_upload

                    )

                );

            }

            else if (data.message) {

                appendBotMessage(data.message);

                setSuggestions(

                    suggestionsForBotMessage(

                        data.message,

                        data.show_upload

                    )

                );

            }



            if (data.show_upload)

                setShowUpload(true);



            if (data.message) {

                const match =

                    data.message.match(

                        /applying for \*\*(.*?)\*\*/

                    );



                if (match)

                    setWelcomeTitle(

                        `Applying for ${match[1]}`

                    );

            }

        }

        catch (err) {

            console.log(err);

        }

    }



    //-------------------------------------
    // Send Chat Message
    //-------------------------------------

    async function sendChatMessage(text = message) {

        if (!text.trim())

            return;



        appendUserMessage(text);

        setMessage("");

        setLoading(true);

        setTyping(true);

        setSuggestions([]);





        try {

                const response = await fetch(`${API_URL}/candidate/chat`, {

                    method: "POST",
                    credentials: "include",


                    headers: {

                        "Content-Type": "application/json"

                    },

                    body: JSON.stringify({

                        message: text,

                        session_id: currentSessionId

                    })

                });

                const data = await response.json();

                setTyping(false);

                appendBotMessage(data.answer);

                if (data.session_id) {

                    setCurrentSessionId(data.session_id);

                }

                setShowUpload(data.show_upload);

                setSuggestions(

                    suggestionsForBotMessage(

                        data.answer,

                        data.show_upload

                    )

                );

            }

            catch (error) {

                console.error(error);

                setTyping(false);

                appendBotMessage(

                    "Something went wrong. Please try again."

                );

            }

            finally {

                setLoading(false);

            }

        }

        //-------------------------------------
        // Upload Resume
        //-------------------------------------

        async function uploadResume() {

            if (!selectedFile) {

                alert("Please choose a resume.");

                return;

            }

            const formData = new FormData();

            formData.append("file", selectedFile);

            setTyping(true);

            try {

                const response = await fetch(

                    `${API_URL}/candidate/upload-resume`,

                    {
                        credentials: "include",

                        method: "POST",

                        body: formData

                    }

                );

                const result = await response.json();

                setTyping(false);

                appendBotMessage(result.message);

                setShowUpload(result.show_upload);

                setSuggestions(

                    suggestionsForBotMessage(

                        result.message,

                        result.show_upload

                    )

                );

                setSelectedFile(null);

                if (fileInputRef.current) {

                    fileInputRef.current.value = "";

                }

            }

            catch (error) {

                console.error(error);

                setTyping(false);

                alert("Upload Failed.");

            }

        }

        //-------------------------------------
        // Suggestion Click
        //-------------------------------------

        function handleSuggestion(chip) {

            if (

                chip.includes("Upload my resume")

            ) {

                setShowUpload(true);

                fileInputRef.current.click();

                return;

            }

            const text = chip

                .replace(/^[^\w]+/, "")

                .trim();

            sendChatMessage(

                text.toLowerCase() ===

                    "apply now"

                    ? "Apply"

                    : text

            );

        }

        //-------------------------------------
        // New Chat
        //-------------------------------------

        async function handleNewChat() {

            try {

                await fetch(`${API_URL}/candidate/chat/new`,{

                    method: "POST",
                    credentials: "include",
                    

                });
                
                

                setMessages([]);

                setSuggestions([]);

                setCurrentSessionId(null);

                setShowUpload(false);

                setWelcomeTitle(

                    "AI Recruitment Assistant"

                );

                loadGreeting();

            }

            catch (err) {

                console.log(err);

            }

        }

        //-------------------------------------
        // Logout
        //-------------------------------------

    async function logout() {

        try {

            await fetch(
                `${API_URL}/candidate/api/logout`,
                {
                    method: "POST",
                    credentials: "include",
                }
            );

        }

        catch (err) {

            console.log(err);

        }

        navigate("/candidate/login");

    }

        //-------------------------------------
    // UI
    //-------------------------------------

    return (

        <div className="candidate-chat-container">

            {/* Sidebar */}

            <div className="sidebar">

                <h2>🤖 AI Recruiter</h2>

                <button
                    className="new-chat"
                    onClick={handleNewChat}
                >
                    + New Chat
                </button>

                <div className="sidebar-menu">

                    <div className="menu-item active">
                        💬 Chat
                    </div>

                    <div className="menu-item">
                        📄 My Applications
                    </div>

                    <div className="menu-item">
                        👤 Profile
                    </div>

                    <div className="menu-item">
                        ⚙ Settings
                    </div>

                </div>

                <button
                    className="logout-btn"
                    onClick={logout}
                >
                    🚪 Logout
                </button>

            </div>

            {/* Main */}

            <div className="main">

                <div className="welcome">

                    <h1>{welcomeTitle}</h1>

                    <p>
                        Ask me anything about this role,
                        then apply whenever you're ready.
                    </p>

                </div>

                {/* Messages */}

                <div
                    id="messages"
                    className="messages"
                >

                    {messages.map((msg, index) => (

                        <div
                            key={index}
                            className={
                                msg.role === "user"
                                    ? "user-msg"
                                    : "bot-msg"
                            }
                        >

                            {msg.content}

                        </div>

                    ))}

                    {typing && (

                        <div className="bot-msg typing-indicator">

                            <span></span>

                            <span></span>

                            <span></span>

                        </div>

                    )}

                    <div ref={messagesEndRef}></div>

                </div>

                {/* Resume Upload */}

                {showUpload && (

                    <div className="upload-card">

                        <h3>
                            📄 Resume Required
                        </h3>

                        <p>
                            Please upload your resume
                            to continue your application.
                        </p>

                        <div className="upload-row">

                            <label
                                htmlFor="resumeFile"
                                className="upload-box"
                            >
                                📎 Choose Resume
                            </label>

                            <input
                                id="resumeFile"
                                ref={fileInputRef}
                                type="file"
                                hidden
                                onChange={(e) =>
                                    setSelectedFile(
                                        e.target.files[0]
                                    )
                                }
                            />

                            <span id="fileName">

                                {selectedFile
                                    ? selectedFile.name
                                    : ""}

                            </span>

                            <button
                                id="uploadBtn"
                                type="button"
                                onClick={uploadResume}
                            >
                                Upload
                            </button>

                        </div>

                    </div>

                )}




                                {/* Suggestions */}

                {suggestions.length > 0 && (

                    <div className="suggestions-bar">

                        {suggestions.map((chip, index) => (

                            <button
                                key={index}
                                type="button"
                                className="chip"
                                onClick={() =>
                                    handleSuggestion(chip)
                                }
                            >
                                {chip}
                            </button>

                        ))}

                    </div>

                )}

                {/* Bottom Chat Input */}

                <form
                    className="bottom"
                    onSubmit={(e) => {

                        e.preventDefault();

                        sendChatMessage();

                    }}
                >

                    <input
                        id="message"
                        type="text"
                        placeholder="Ask about salary, skills, benefits..."
                        autoComplete="off"
                        value={message}
                        disabled={loading}
                        onChange={(e) =>
                            setMessage(e.target.value)
                        }
                    />

                    <button
                        id="sendBtn"
                        type="submit"
                        disabled={loading}
                    >
                        {loading ? "..." : "➜"}
                    </button>

                </form>

            </div>

        </div>

    );
}