import React, { useState } from 'react';
import styles from './MemorySearch.module.css';

interface MemoryItem {
  id: string;
  content: string;
  memory_type: string;
  relevance: number;
  created_at: string;
}

interface MemorySearchProps {
  onResults: (results: MemoryItem[]) => void;
}

const API_BASE_URL = 'http://localhost:8000';

export const MemorySearch: React.FC<MemorySearchProps> = ({ onResults }) => {
  const [query, setQuery] = useState('');
  const [searching, setSearching] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setSearching(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/v1/memory/search?query=${encodeURIComponent(query)}`
      );
      if (response.ok) {
        const data = await response.json();
        onResults(data.results);
      }
    } catch (error) {
      console.error('Search error:', error);
    } finally {
      setSearching(false);
    }
  };

  return (
    <form className={styles.form} onSubmit={handleSearch}>
      <div className={styles.inputWrapper}>
        <span className={styles.searchIcon}>🔍</span>
        <input
          type="text"
          className={styles.input}
          placeholder="Search memories..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        {query && (
          <button
            type="button"
            className={styles.clearBtn}
            onClick={() => {
              setQuery('');
              onResults([]);
            }}
          >
            ×
          </button>
        )}
      </div>
      <button type="submit" className={styles.searchBtn} disabled={searching}>
        {searching ? 'Searching...' : 'Search'}
      </button>
    </form>
  );
};
