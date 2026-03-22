import React from 'react';
import styles from './ThinkingIndicator.module.css';

interface ThinkingStep {
  step: number;
  phase: string;
  content: string;
}

interface ThinkingIndicatorProps {
  steps: ThinkingStep[];
  currentStep?: string;
}

const phaseLabels: Record<string, string> = {
  analyzing: 'Analyzing your request...',
  context: 'Retrieving relevant context...',
  reasoning: 'Reasoning through the problem...',
  verification: 'Verifying the reasoning...',
  synthesizing: 'Synthesizing a response...',
  finalizing: 'Finalizing the answer...',
};

export const ThinkingIndicator: React.FC<ThinkingIndicatorProps> = ({
  steps,
  currentStep,
}) => {
  const currentPhase = steps.length > 0 ? steps[steps.length - 1].phase : 'analyzing';

  return (
    <div className={styles.container}>
      <div className={styles.avatar}>
        <span className={styles.avatarIcon}>🤖</span>
        <span className={styles.thinkingDot} />
      </div>
      <div className={styles.content}>
        <div className={styles.header}>
          <span className={styles.label}>NexusMind is thinking</span>
          <div className={styles.dots}>
            <span className={styles.dot} />
            <span className={styles.dot} />
            <span className={styles.dot} />
          </div>
        </div>
        <div className={styles.phase}>
          {phaseLabels[currentPhase] || 'Processing...'}
        </div>
        {steps.length > 0 && (
          <div className={styles.progress}>
            {steps.map((step, i) => (
              <div
                key={i}
                className={`${styles.progressStep} ${
                  i === steps.length - 1 ? styles.active : styles.completed
                }`}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
