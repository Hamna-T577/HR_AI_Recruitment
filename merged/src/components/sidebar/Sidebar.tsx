import { useState } from "react";
import { Plus, Bot, PanelLeftClose, PanelLeftOpen } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useAppContext } from "@/context/AppContext";
import { useConversations } from "@/hooks/useConversations";
import { ConversationItem } from "./ConversationItem";
import { Button } from "@/components/ui/button";
import { cn } from "@/utils/cn";

export function Sidebar() {
  const { state } = useAppContext();
  const { startNewChat, openChat, removeChat } = useConversations();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const content = (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-2 px-4 pt-5 pb-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-500 text-white">
          <Bot className="h-4 w-4" />
        </div>
        {!collapsed && <span className="font-display font-semibold text-ink">HR Assistant</span>}
        <button
          className="ml-auto hidden rounded-lg p-1.5 text-ink-faint hover:bg-canvas md:block"
          onClick={() => setCollapsed((c) => !c)}
          aria-label="Toggle sidebar"
        >
          {collapsed ? <PanelLeftOpen className="h-4 w-4" /> : <PanelLeftClose className="h-4 w-4" />}
        </button>
      </div>

      <div className="px-3">
        <Button
          variant="brand"
          className={cn("w-full", collapsed && "px-0")}
          onClick={() => {
            startNewChat();
            setMobileOpen(false);
          }}
        >
          <Plus className="h-4 w-4" />
          {!collapsed && "New Chat"}
        </Button>
      </div>

      {!collapsed && (
        <div className="mt-5 flex-1 overflow-y-auto scrollbar-thin px-3 pb-4">
          <p className="mb-2 px-1 text-xs font-medium uppercase tracking-wide text-ink-faint">
            Recent conversations
          </p>
          <div className="space-y-1">
            {state.chatsList.length === 0 && (
              <p className="px-2 py-4 text-xs text-ink-faint">No conversations yet.</p>
            )}
            {state.chatsList.map((chat) => (
              <ConversationItem
                key={chat.chat_id}
                chat={chat}
                active={chat.chat_id === state.chatId}
                onSelect={() => {
                  openChat(chat.chat_id);
                  setMobileOpen(false);
                }}
                onDelete={() => removeChat(chat.chat_id)}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );

  return (
    <>
      {/* Desktop */}
      <motion.aside
        animate={{ width: collapsed ? 76 : 272 }}
        transition={{ duration: 0.2, ease: "easeOut" }}
        className="sticky top-0 hidden h-screen shrink-0 border-r border-line bg-surface md:block"
      >
        {content}
      </motion.aside>

      {/* Mobile toggle */}
      <button
        className="fixed left-3 top-3 z-30 rounded-xl border border-line bg-surface p-2 shadow-soft md:hidden"
        onClick={() => setMobileOpen(true)}
        aria-label="Open menu"
      >
        <PanelLeftOpen className="h-5 w-5 text-ink" />
      </button>

      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              className="fixed inset-0 z-40 bg-ink/40 md:hidden"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
            />
            <motion.aside
              className="fixed left-0 top-0 z-50 h-screen w-72 bg-surface shadow-lift md:hidden"
              initial={{ x: -288 }}
              animate={{ x: 0 }}
              exit={{ x: -288 }}
              transition={{ duration: 0.2, ease: "easeOut" }}
            >
              {content}
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </>
  );
}
