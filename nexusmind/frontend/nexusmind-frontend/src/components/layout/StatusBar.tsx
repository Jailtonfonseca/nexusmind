import React, { useState, useEffect } from 'react';
import styles from './StatusBar.module.css';

interface StatusInfo {
  model: string;
  memoryItems: number;
  uptime: string;
}

export const StatusBar: React.FC = () => {
  const [status, setStatus] = useState<StatusInfo>({
    model: 'llama3.2:latest',
    memoryItems: 0,
    uptime: '0h 0m',
  });

  useEffect(() => {
    // Fetch status from API
    const fetchStatus = async () => {
      try {
        const response = await fetch('/api/v1/metrics/health');
        if (response.ok) {
          const data = await response.json();
          setStatus((prev) => ({
            ...prev,
            model: data.model_connected ? 'llama3.2:latest' : 'Not Connected',
          }));
        }
      } catch {
        // Use default values
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <footer className={styles.statusBar}>
      <div className={styles.left}>
        <span className={styles.item}>
          <span className={styles.label}>Model:</span>
          <span className={styles.value}>{status.model}</span>
        </span>
        <span className={styles.divider}>|</span>
        <span className={styles.item}>
          <span className={styles.label}>Memory:</span>
          <span className={styles.value}>{status.memoryItems} items</span>
        </span>
      </div>
      <div className={styles.right}>
        <span className={styles.item}>
          <span className={styles.label}>Uptime:</span>
          <span className={styles.value}>{status.uptime}</span>
        </span>
      </div>
    </footer>
  );
};
