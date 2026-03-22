import React from 'react';
import styles from './MetricChart.module.css';

interface ChartData {
  value: number;
  time?: number;
  label?: string;
}

interface MetricChartProps {
  title: string;
  data: ChartData[];
  type?: 'line' | 'bar';
  color?: string;
}

export const MetricChart: React.FC<MetricChartProps> = ({
  title,
  data,
  type = 'line',
  color = '#00D4FF',
}) => {
  const maxValue = Math.max(...data.map((d) => d.value));
  const minValue = Math.min(...data.map((d) => d.value));
  const range = maxValue - minValue || 1;

  const getY = (value: number) => {
    return 100 - ((value - minValue) / range) * 100;
  };

  return (
    <div className={styles.card}>
      <h3 className={styles.title}>{title}</h3>
      <div className={styles.chart}>
        {type === 'line' ? (
          <svg className={styles.svg} viewBox="0 0 100 100" preserveAspectRatio="none">
            <defs>
              <linearGradient id="gradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={color} stopOpacity="0.3" />
                <stop offset="100%" stopColor={color} stopOpacity="0" />
              </linearGradient>
            </defs>
            <path
              d={data
                .map((d, i) => {
                  const x = (i / (data.length - 1)) * 100;
                  const y = getY(d.value);
                  return i === 0 ? `M ${x} ${y}` : `L ${x} ${y}`;
                })
                .join(' ')}
              fill="none"
              stroke={color}
              strokeWidth="0.5"
            />
            <path
              d={`
                ${data
                  .map((d, i) => {
                    const x = (i / (data.length - 1)) * 100;
                    const y = getY(d.value);
                    return i === 0 ? `M ${x} ${y}` : `L ${x} ${y}`;
                  })
                  .join(' ')}
                L 100 100 L 0 100 Z
              `}
              fill="url(#gradient)"
            />
          </svg>
        ) : (
          <div className={styles.bars}>
            {data.map((d, i) => (
              <div key={i} className={styles.barContainer}>
                <div
                  className={styles.bar}
                  style={{
                    height: `${(d.value / maxValue) * 100}%`,
                    backgroundColor: color,
                  }}
                />
                <span className={styles.barLabel}>{d.label}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
