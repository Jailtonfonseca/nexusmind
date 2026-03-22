import React from 'react';
import styles from './SkillLog.module.css';

interface SkillLogItem {
  id: string;
  skill_id: string;
  skill_name: string;
  params: Record<string, unknown>;
  result: Record<string, unknown> | null;
  status: string;
  execution_time_ms: number | null;
  created_at: string;
}

interface SkillLogProps {
  log: SkillLogItem;
}

const statusIcons: Record<string, string> = {
  success: '✅',
  error: '❌',
  timeout: '⏱️',
};

export const SkillLog: React.FC<SkillLogProps> = ({ log }) => {
  const formatTime = (dateStr: string) => {
    const date = new Date(dateStr);
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    }).format(date);
  };

  const icon = statusIcons[log.status] || '⚡';
  const paramsPreview = JSON.stringify(log.params).substring(0, 50) + '...';

  return (
    <div className={styles.log}>
      <div className={styles.status}>
        <span className={styles.icon}>{icon}</span>
      </div>
      <div className={styles.content}>
        <span className={styles.skillName}>{log.skill_name}</span>
        <span className={styles.params}>{paramsPreview}</span>
      </div>
      <div className={styles.meta}>
        <span className={styles.time}>{formatTime(log.created_at)}</span>
        {log.execution_time_ms && (
          <span className={styles.duration}>{log.execution_time_ms}ms</span>
        )}
      </div>
    </div>
  );
};
