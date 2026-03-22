import React, { useState } from 'react';
import styles from './MemoryCard.module.css';

interface MemoryItem {
  id: string;
  content: string;
  memory_type: string;
  relevance: number;
  created_at: string;
}

interface MemoryCardProps {
  memory: MemoryItem;
  onDelete: () => void;
}

const typeColors: Record<string, string> = {
  fact: '#00D4FF',
  concept: '#8B5CF6',
  preference: '#10B981',
  skill: '#F59E0B',
};

const typeIcons: Record<string, string> = {
  fact: '📝',
  concept: '💡',
  preference: '❤️',
  skill: '⚡',
};

export const MemoryCard: React.FC<MemoryCardProps> = ({ memory, onDelete }) => {
  const [expanded, setExpanded] = useState(false);

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  };

  const color = typeColors[memory.memory_type] || '#64748B';
  const icon = typeIcons[memory.memory_type] || '📄';

  return (
    <div className={styles.card}>
      <div className={styles.header}>
        <div className={styles.type} style={{ backgroundColor: color }}>
          <span className={styles.icon}>{icon}</span>
          <span className={styles.typeName}>{memory.memory_type}</span>
        </div>
        <div className={styles.actions}>
          <button className={styles.actionBtn} title="Edit">✏️</button>
          <button className={styles.actionBtn} onClick={onDelete} title="Delete">🗑️</button>
        </div>
      </div>

      <div className={styles.content}>
        <p className={`${styles.text} ${expanded ? styles.expanded : ''}`}>
          {memory.content}
        </p>
        {memory.content.length > 150 && (
          <button
            className={styles.expandBtn}
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? 'Show less' : 'Show more'}
          </button>
        )}
      </div>

      <div className={styles.footer}>
        <div className={styles.relevance}>
          <span className={styles.relevanceLabel}>Relevance</span>
          <div className={styles.relevanceBar}>
            <div
              className={styles.relevanceFill}
              style={{ width: `${memory.relevance * 100}%` }}
            />
          </div>
          <span className={styles.relevanceValue}>
            {Math.round(memory.relevance * 100)}%
          </span>
        </div>
        <span className={styles.date}>{formatDate(memory.created_at)}</span>
      </div>
    </div>
  );
};
