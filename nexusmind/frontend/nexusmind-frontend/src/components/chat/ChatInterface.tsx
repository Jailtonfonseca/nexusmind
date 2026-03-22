import React, { useState, useRef, useEffect } from 'react';
import { MessageBubble } from './MessageBubble';
import { MessageInput } from './MessageInput';
import { ThinkingIndicator } from './ThinkingIndicator';
import styles from './ChatInterface.module.css';

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  thinkingProcess?: ThinkingStep[];
  timestamp: Date;
}

export interface ThinkingStep {
  step: number;
  phase: string;
  content: string;
}

const API_BASE_URL = 'http://localhost:8000';

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [thinkingSteps, setThinkingSteps] = useState<ThinkingStep[]>([]);
  const [currentThinkingStep, setCurrentThinkingStep] = useState<string>('');
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [model, setModel] = useState('llama3.2:latest');
  const [thinkingLevel, setThinkingLevel] = useState(1);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, thinkingSteps]);

  const sendMessage = async (content: string) => {
    if (!content.trim() || isLoading) return;

    const userMessage: Message = {
      id: `msg_${Date.now()}`,
      role: 'user',
      content: content.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setThinkingSteps([]);

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/completions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: content.trim(),
          conversation_id: conversationId,
          model: model,
          thinking_level: thinkingLevel,
          stream: false,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();

      if (data.conversation_id && !conversationId) {
        setConversationId(data.conversation_id);
      }

      const assistantMessage: Message = {
        id: data.message_id,
        role: 'assistant',
        content: data.content,
        thinkingProcess: data.thinking_process?.steps || [],
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        id: `msg_${Date.now()}`,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setThinkingSteps([]);
      setCurrentThinkingStep('');
    }
  };

  const clearConversation = () => {
    setMessages([]);
    setConversationId(null);
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div className={styles.headerLeft}>
          <h2 className={styles.title}>Chat with NexusMind</h2>
          <span className={styles.modelBadge}>{model}</span>
        </div>
        <div className={styles.headerRight}>
          <select
            className={styles.select}
            value={thinkingLevel}
            onChange={(e) => setThinkingLevel(Number(e.target.value))}
          >
            <option value={0}>Instant</option>
            <option value={1}>Standard</option>
            <option value={2}>Deep</option>
            <option value={3}>Comprehensive</option>
          </select>
          <button className={styles.clearBtn} onClick={clearConversation}>
            Clear
          </button>
        </div>
      </div>

      <div className={styles.messages}>
        {messages.length === 0 && (
          <div className={styles.emptyState}>
            <div className={styles.emptyIcon}>💬</div>
            <h3 className={styles.emptyTitle}>Start a conversation</h3>
            <p className={styles.emptyText}>
              Ask NexusMind anything. Your personal AI assistant is ready to help.
            </p>
          </div>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && (
          <div className={styles.loadingContainer}>
            <ThinkingIndicator
              steps={thinkingSteps}
              currentStep={currentThinkingStep}
            />
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <MessageInput onSend={sendMessage} isLoading={isLoading} />
    </div>
  );
};
