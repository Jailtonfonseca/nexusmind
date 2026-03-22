import React, { useState, useEffect } from 'react';
import { MemoryCard } from './MemoryCard';
import { MemoryGraph } from './MemoryGraph';
import { MemorySearch } from './MemorySearch';
import styles from './MemoryPage.module.css';

interface MemoryItem {
  id: string;
  content: string;
  memory_type: string;
  relevance: number;
  created_at: string;
}

const API_BASE_URL = 'http://localhost:8000';

export const MemoryPage: React.FC = () => {
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState<'list' | 'graph'>('list');
  const [filterType, setFilterType] = useState<string>('all');
  const [stats, setStats] = useState({ total: 0, by_type: {} as Record<string, number> });

  useEffect(() => {
    fetchMemories();
  }, []);

  const fetchMemories = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/memory`);
      if (response.ok) {
        const data = await response.json();
        setMemories(data);
        calculateStats(data);
      }
    } catch (error) {
      console.error('Error fetching memories:', error);
    } finally {
      setLoading(false);
    }
  };

  const calculateStats = (data: MemoryItem[]) => {
    const by_type: Record<string, number> = {};
    data.forEach((m) => {
      by_type[m.memory_type] = (by_type[m.memory_type] || 0) + 1;
    });
    setStats({ total: data.length, by_type });
  };

  const filteredMemories = memories.filter(
    (m) => filterType === 'all' || m.memory_type === filterType
  );

  const deleteMemory = async (id: string) => {
    try {
      await fetch(`${API_BASE_URL}/api/v1/memory/${id}`, { method: 'DELETE' });
      setMemories((prev) => prev.filter((m) => m.id !== id));
    } catch (error) {
      console.error('Error deleting memory:', error);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div className={styles.headerLeft}>
          <h1 className={styles.title}>Memory Bank</h1>
          <span className={styles.count}>{stats.total} memories</span>
        </div>
        <div className={styles.headerRight}>
          <div className={styles.viewToggle}>
            <button
              className={`${styles.viewBtn} ${viewMode === 'list' ? styles.active : ''}`}
              onClick={() => setViewMode('list')}
            >
              📋 List
            </button>
            <button
              className={`${styles.viewBtn} ${viewMode === 'graph' ? styles.active : ''}`}
              onClick={() => setViewMode('graph')}
            >
              🕸️ Graph
            </button>
          </div>
        </div>
      </div>

      <div className={styles.stats}>
        {Object.entries(stats.by_type).map(([type, count]) => (
          <div key={type} className={styles.statCard}>
            <span className={styles.statValue}>{count}</span>
            <span className={styles.statLabel}>{type}</span>
          </div>
        ))}
      </div>

      <MemorySearch onResults={(results) => setMemories(results)} />

      <div className={styles.filters}>
        <button
          className={`${styles.filterBtn} ${filterType === 'all' ? styles.active : ''}`}
          onClick={() => setFilterType('all')}
        >
          All
        </button>
        <button
          className={`${styles.filterBtn} ${filterType === 'fact' ? styles.active : ''}`}
          onClick={() => setFilterType('fact')}
        >
          Facts
        </button>
        <button
          className={`${styles.filterBtn} ${filterType === 'concept' ? styles.active : ''}`}
          onClick={() => setFilterType('concept')}
        >
          Concepts
        </button>
        <button
          className={`${styles.filterBtn} ${filterType === 'preference' ? styles.active : ''}`}
          onClick={() => setFilterType('preference')}
        >
          Preferences
        </button>
        <button
          className={`${styles.filterBtn} ${filterType === 'skill' ? styles.active : ''}`}
          onClick={() => setFilterType('skill')}
        >
          Skills
        </button>
      </div>

      <div className={styles.content}>
        {loading ? (
          <div className={styles.loading}>Loading memories...</div>
        ) : viewMode === 'list' ? (
          <div className={styles.grid}>
            {filteredMemories.map((memory) => (
              <MemoryCard
                key={memory.id}
                memory={memory}
                onDelete={() => deleteMemory(memory.id)}
              />
            ))}
            {filteredMemories.length === 0 && (
              <div className={styles.empty}>No memories found</div>
            )}
          </div>
        ) : (
          <MemoryGraph memories={filteredMemories} />
        )}
      </div>
    </div>
  );
};
