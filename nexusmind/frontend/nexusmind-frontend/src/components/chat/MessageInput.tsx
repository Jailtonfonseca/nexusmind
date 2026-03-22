import React, { useState, useRef, KeyboardEvent } from 'react';
import styles from './MessageInput.module.css';

interface MessageInputProps {
  onSend: (message: string) => void;
  isLoading?: boolean;
}

export const MessageInput: React.FC<MessageInputProps> = ({ onSend, isLoading }) => {
  const [message, setMessage] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = () => {
    if (message.trim() && !isLoading) {
      onSend(message.trim());
      setMessage('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);
    const textarea = e.target;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px';
  };

  const isDisabled = isLoading || !message.trim();

  return (
    <div className={styles.container}>
      <div className={styles.inputWrapper}>
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          placeholder="Type your message... (Shift+Enter for new line)"
          value={message}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
          rows={1}
        />
        <div className={styles.actions}>
          <button
            className={styles.sendBtn}
            onClick={handleSend}
            disabled={isDisabled}
            title="Send message"
          >
            {isLoading ? (
              <span className={styles.spinner}>⏳</span>
            ) : (
              <span>➤</span>
            )}
          </button>
        </div>
      </div>
      <div className={styles.hint}>
        <span className={styles.hintItem}>
          <kbd>Enter</kbd> to send
        </span>
        <span className={styles.hintItem}>
          <kbd>Shift</kbd>+<kbd>Enter</kbd> for new line
        </span>
        <span className={styles.hintItem}>
          <kbd>/</kbd> for skills
        </span>
      </div>
    </div>
  );
};
