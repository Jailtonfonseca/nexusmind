import React from 'react';
import styles from './SkillCard.module.css';

interface Skill {
  id: string;
  name: string;
  description: string;
  enabled: boolean;
  config: Record<string, unknown>;
  usage_count: number;
  last_used: string | null;
}

interface SkillCardProps {
  skill: Skill;
  onToggle: (enabled: boolean) => void;
  onExecute: () => void;
  isExecuting: boolean;
}

const skillIcons: Record<string, string> = {
  web_search: '🔍',
  calculator: '🧮',
  file_ops: '📁',
  code_exec: '💻',
};

export const SkillCard: React.FC<SkillCardProps> = ({
  skill,
  onToggle,
  onExecute,
  isExecuting,
}) => {
  const icon = skillIcons[skill.name] || '⚡';

  const formatLastUsed = (dateStr: string | null) => {
    if (!dateStr) return 'Never';
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    const diffDays = Math.floor(diffHours / 24);
    return `${diffDays}d ago`;
  };

  return (
    <div className={`${styles.card} ${!skill.enabled ? styles.disabled : ''}`}>
      <div className={styles.header}>
        <div className={styles.iconWrapper}>
          <span className={styles.icon}>{icon}</span>
        </div>
        <label className={styles.toggle}>
          <input
            type="checkbox"
            checked={skill.enabled}
            onChange={(e) => onToggle(e.target.checked)}
          />
          <span className={styles.slider} />
        </label>
      </div>

      <h3 className={styles.name}>{skill.name.replace('_', ' ')}</h3>
      <p className={styles.description}>{skill.description}</p>

      <div className={styles.stats}>
        <div className={styles.stat}>
          <span className={styles.statValue}>{skill.usage_count}</span>
          <span className={styles.statLabel}>Uses</span>
        </div>
        <div className={styles.stat}>
          <span className={styles.statValue}>{formatLastUsed(skill.last_used)}</span>
          <span className={styles.statLabel}>Last used</span>
        </div>
      </div>

      <button
        className={styles.executeBtn}
        onClick={onExecute}
        disabled={!skill.enabled || isExecuting}
      >
        {isExecuting ? 'Executing...' : 'Execute'}
      </button>
    </div>
  );
};
