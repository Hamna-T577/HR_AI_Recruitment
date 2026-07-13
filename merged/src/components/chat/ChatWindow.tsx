import { useAppContext } from "@/context/AppContext";
import { MessageBubble } from "./MessageBubble";
import { TypingLoader } from "./TypingLoader";
import { useAutoScroll } from "@/hooks/useAutoScroll";

export function ChatWindow() {
  const { state } = useAppContext();
  const bottomRef = useAutoScroll([state.messages.length, state.chatSending]);

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-4 px-4 py-6 md:px-8">
      {state.messages.map((msg, idx) => (
        <MessageBubble key={idx} message={msg} />
      ))}
      {state.chatSending && <TypingLoader />}
      <div ref={bottomRef} />
    </div>
  );
}
