import React from 'react';
import styles from './ThinkingPanel.module.css';

interface ThinkingStep {
  step: number;
  phase: string;
  content: string;
}

interface ThinkingPanelProps {
  steps: ThinkingStep[];
}

const phaseIcons: Record<string, string> = {
  analyzing: '🔍',
  context: '📚',
  reasoning: '🧠',
  verification: '✅',
  synthesizing: '🔮',
  finalizing: '✨',
};

const phaseColors: Record<string, string> = {
  analyzing: '#3B82F6',
  context: '#8B5CF6',
  reasoning: '#00D4FF',
  verification: '#10B981',
  synthesizing: '#F59E0B',
  finalizing: '#10B981',
};

export const ThinkingPanel: React.FC<ThinkingPanelProps> = ({ steps }) => {
  return (
    <div className={styles.panel}>
      <div className={styles.header}>
        <span className={styles.headerIcon}>🧠</span>
        <span className={styles.headerText}>Thinking Process</span>
      </div>
      <div className={styles.steps}>
        {steps.map((step, index) => (
          <div key={index} className={styles.step}>
            <div
              className={styles.stepIndicator}
              style={{ backgroundColor: phaseColors[step.phase] || '#64748B' }}
            >
              <span className={styles.stepIcon}>
                {phaseIcons[step.phase] || '💭'}
              </span>
            </div>
            <div className={styles.stepContent}>
              <div className={styles.stepHeader}>
                <span className={styles.stepNumber}>Step {step.step}</span>
                <span
                  className={styles.stepPhase}
                  style={{ color: phaseColors[step.phase] || '#64748B' }}
                >
                  {step.phase.charAt(0).toUpperCase() + step.phase.slice(1)}
                </span>
              </div>
              <p className={styles.stepText}>{step.content}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
