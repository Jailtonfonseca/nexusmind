import React, { useState, useEffect } from 'react';
import { SkillCard } from './SkillCard';
import { SkillLog } from './SkillLog';
import styles from './SkillsPage.module.css';

interface Skill {
  id: string;
  name: string;
  description: string;
  enabled: boolean;
  config: Record<string, unknown>;
  usage_count: number;
  last_used: string | null;
}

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

const API_BASE_URL = 'http://localhost:8000';

export const SkillsPage: React.FC = () => {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [logs, setLogs] = useState<SkillLogItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [executingSkill, setExecutingSkill] = useState<string | null>(null);
  const [executionResult, setExecutionResult] = useState<string | null>(null);

  useEffect(() => {
    fetchSkills();
    fetchLogs();
  }, []);

  const fetchSkills = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/skills`);
      if (response.ok) {
        const data = await response.json();
        setSkills(data);
      }
    } catch (error) {
      console.error('Error fetching skills:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLogs = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/skills/logs/recent?limit=10`);
      if (response.ok) {
        const data = await response.json();
        setLogs(data);
      }
    } catch (error) {
      console.error('Error fetching logs:', error);
    }
  };

  const toggleSkill = async (skillName: string, enabled: boolean) => {
    try {
      await fetch(`${API_BASE_URL}/api/v1/skills/${skillName}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enabled }),
      });
      setSkills((prev) =>
        prev.map((s) => (s.name === skillName ? { ...s, enabled } : s))
      );
    } catch (error) {
      console.error('Error toggling skill:', error);
    }
  };

  const executeSkill = async (skillName: string) => {
    setExecutingSkill(skillName);
    setExecutionResult(null);

    const defaultParams: Record<string, unknown> = {
      web_search: { query: 'latest AI news', count: 3 },
      calculator: { expression: '2 + 2 * 10' },
      code_exec: { code: 'print("Hello, World!")', language: 'python' },
      file_ops: { action: 'list', path: '.' },
    };

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/skills/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          skill: skillName,
          params: defaultParams[skillName] || {},
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setExecutionResult(JSON.stringify(data.result, null, 2));
        fetchLogs();
      }
    } catch (error) {
      console.error('Error executing skill:', error);
    } finally {
      setExecutingSkill(null);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>Skills Hub</h1>
        <button className={styles.addBtn}>+ Add Skill</button>
      </div>

      <div className={styles.grid}>
        {loading ? (
          <div className={styles.loading}>Loading skills...</div>
        ) : (
          skills.map((skill) => (
            <SkillCard
              key={skill.id}
              skill={skill}
              onToggle={(enabled) => toggleSkill(skill.name, enabled)}
              onExecute={() => executeSkill(skill.name)}
              isExecuting={executingSkill === skill.name}
            />
          ))
        )}
      </div>

      {executionResult && (
        <div className={styles.resultPanel}>
          <div className={styles.resultHeader}>
            <h3>Execution Result</h3>
            <button onClick={() => setExecutionResult(null)}>×</button>
          </div>
          <pre className={styles.resultContent}>{executionResult}</pre>
        </div>
      )}

      <div className={styles.logsSection}>
        <h2 className={styles.logsTitle}>Execution Log</h2>
        <div className={styles.logs}>
          {logs.length === 0 ? (
            <div className={styles.noLogs}>No executions yet</div>
          ) : (
            logs.map((log) => <SkillLog key={log.id} log={log} />)
          )}
        </div>
      </div>
    </div>
  );
};
