import React, { useState, useEffect } from 'react';
import { MetricCard } from './MetricCard';
import { MetricChart } from './MetricChart';
import styles from './MetricsPage.module.css';

interface MetricsData {
  realtime: {
    response_time_ms: number;
    request_count: number;
    error_count: number;
    success_rate: number;
    active_conversations: number;
    memory_items: number;
    cpu_usage: number;
    memory_usage: number;
  };
  uptime_seconds: number;
}

const API_BASE_URL = 'http://localhost:8000';

export const MetricsPage: React.FC = () => {
  const [metrics, setMetrics] = useState<MetricsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('1H');

  useEffect(() => {
    fetchMetrics();
    const interval = setInterval(fetchMetrics, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchMetrics = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/metrics/dashboard`);
      if (response.ok) {
        const data = await response.json();
        setMetrics(data);
      }
    } catch (error) {
      console.error('Error fetching metrics:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatUptime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  if (loading || !metrics) {
    return (
      <div className={styles.container}>
        <div className={styles.loading}>Loading metrics...</div>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div className={styles.headerLeft}>
          <h1 className={styles.title}>System Metrics</h1>
          <div className={styles.liveIndicator}>
            <span className={styles.liveDot} />
            Live
          </div>
        </div>
        <div className={styles.headerRight}>
          <select
            className={styles.select}
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
          >
            <option value="15M">15 Minutes</option>
            <option value="1H">1 Hour</option>
            <option value="6H">6 Hours</option>
            <option value="24H">24 Hours</option>
          </select>
        </div>
      </div>

      <div className={styles.grid}>
        <MetricCard
          title="Response Time"
          value={`${Math.round(metrics.realtime.response_time_ms)}ms`}
          subtitle="Average"
          trend={metrics.realtime.response_time_ms < 500 ? 'up' : 'down'}
        />
        <MetricCard
          title="Request Volume"
          value={metrics.realtime.request_count.toString()}
          subtitle="Last minute"
          trend="neutral"
        />
        <MetricCard
          title="Success Rate"
          value={`${metrics.realtime.success_rate.toFixed(1)}%`}
          subtitle="All time"
          trend={metrics.realtime.success_rate > 95 ? 'up' : 'down'}
        />
        <MetricCard
          title="Active Conversations"
          value={metrics.realtime.active_conversations.toString()}
          subtitle="Now"
          trend="neutral"
        />
      </div>

      <div className={styles.chartsGrid}>
        <MetricChart
          title="Response Time History"
          data={[...Array(20)].map((_, i) => ({
            value: metrics.realtime.response_time_ms + (Math.random() - 0.5) * 200,
            time: i,
          }))}
          color="#00D4FF"
        />
        <MetricChart
          title="System Resources"
          data={[
            { label: 'CPU', value: metrics.realtime.cpu_usage },
            { label: 'Memory', value: metrics.realtime.memory_usage },
          ]}
          type="bar"
          color="#8B5CF6"
        />
      </div>

      <div className={styles.systemInfo}>
        <div className={styles.infoCard}>
          <span className={styles.infoLabel}>Uptime</span>
          <span className={styles.infoValue}>{formatUptime(metrics.uptime_seconds)}</span>
        </div>
        <div className={styles.infoCard}>
          <span className={styles.infoLabel}>Memory Items</span>
          <span className={styles.infoValue}>{metrics.realtime.memory_items}</span>
        </div>
        <div className={styles.infoCard}>
          <span className={styles.infoLabel}>Model</span>
          <span className={styles.infoValue}>llama3.2:latest</span>
        </div>
        <div className={styles.infoCard}>
          <span className={styles.infoLabel}>API Version</span>
          <span className={styles.infoValue}>v1.0.0</span>
        </div>
      </div>
    </div>
  );
};
