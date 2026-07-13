import React from 'react';
import '../styles/globals.css';
import { AppProvider } from '../context/AppContext';
import { Sidebar as ConversationSidebar } from '../components/sidebar/Sidebar';
import { ChatWindow } from '../components/chat/ChatWindow';
import { ChatInput } from '../components/chat/ChatInput';
import { SubmitJobBar } from '../components/common/SubmitJobBar';
import { JobWorkflowPanel } from '../components/common/JobWorkflowPanel';
import { useAppContext } from '../context/AppContext';
import { useConversations } from '../hooks/useConversations';
import { Toaster } from 'sonner';

// The old app's Sidebar (platform nav) + TopNavbar already render around this
// page via MainLayout in App.jsx, so this page only needs to render the chat
// experience itself: a conversation-history rail + the chat window/workflow.
function AssistantBody() {
  const { state } = useAppContext();
  const { sendMessage } = useConversations();

  return (
    <div id="ai-assistant-root" className="flex h-full w-full">
      <ConversationSidebar />
      <div className="flex min-h-0 flex-1 flex-col overflow-y-auto">
        <ChatWindow />
        <SubmitJobBar />
        <JobWorkflowPanel />
        {!state.jobSaved && <ChatInput onSend={sendMessage} disabled={state.chatSending} />}
      </div>
      <Toaster position="top-right" richColors closeButton />
    </div>
  );
}

const AIAssistant = () => {
  return (
    <AppProvider>
      <AssistantBody />
    </AppProvider>
  );
};

export default AIAssistant;
