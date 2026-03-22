import React, { useState } from 'react';
import { ThinkingPanel } from './ThinkingPanel';
import styles from './MessageBubble.module.css';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  thinkingProcess?: ThinkingStep[];
  timestamp: Date;
}

interface ThinkingStep {
  step: number;
  phase: string;
  content: string;
}

interface MessageBubbleProps {
  message: Message;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const [showThinking, setShowThinking] = useState(false);
  const isUser = message.role === 'user';
  const isSystem = message.role === 'system';

  const formatTime = (date: Date) => {
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  };

  if (isSystem) {
    return (
      <div className={styles.systemMessage}>
        <span className={styles.systemIcon}>ℹ️</span>
        <span className={styles.systemContent}>{message.content}</span>
      </div>
    );
  }

  return (
    <div className={`${styles.bubble} ${isUser ? styles.user : styles.assistant}`}>
      <div className={styles.avatar}>
        {isUser ? '👤' : '🤖'}
      </div>
      <div className={styles.content}>
        <div className={styles.header}>
          <span className={styles.role}>{isUser ? 'You' : 'NexusMind'}</span>
          <span className={styles.time}>{formatTime(message.timestamp)}</span>
        </div>

        {message.thinkingProcess && message.thinkingProcess.length > 0 && (
          <button
            className={styles.thinkingToggle}
            onClick={() => setShowThinking(!showThinking)}
          >
            <span className={styles.thinkingIcon}>🧠</span>
            <span>View Thinking Process ({message.thinkingProcess.length} steps)</span>
            <span className={styles.toggleArrow}>{showThinking ? '▲' : '▼'}</span>
          </button>
        )}

        {showThinking && message.thinkingProcess && (
          <ThinkingPanel steps={message.thinkingProcess} />
        )}

        <div className={styles.messageContent}>
          {message.content.split('\n').map((line, i) => (
            <p key={i}>{line || <br />}</p>
          ))}
        </div>

        <div className={styles.actions}>
          <button className={styles.actionBtn} title="Copy">
            📋
          </button>
          <button className={styles.actionBtn} title="Pin to Memory">
            📌
          </button>
          <button className={styles.actionBtn} title="Regenerate">
            🔄
          </button>
        </div>
      </div>
    </div>
  );
};
