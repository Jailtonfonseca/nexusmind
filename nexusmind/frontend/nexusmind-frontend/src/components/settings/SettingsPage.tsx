import React, { useState, useEffect } from 'react';
import styles from './SettingsPage.module.css';

interface Provider {
  type: string;
  name: string;
  model: string;
  is_active: boolean;
  has_api_key: boolean;
  connected?: boolean;
}

interface Model {
  name: string;
  provider: string;
  display_name: string;
  description: string;
  context_window: number;
  supports_streaming: boolean;
}

interface Settings {
  theme: string;
  provider: string;
  model: {
    name: string;
    temperature: number;
    max_tokens: number;
    top_p: number;
  };
  thinking_level: number;
  memory_context_window: number;
}

const API_BASE_URL = 'http://localhost:8000';

export const SettingsPage: React.FC = () => {
  const [settings, setSettings] = useState<Settings>({
    theme: 'dark',
    provider: 'ollama',
    model: {
      name: 'llama3.2:latest',
      temperature: 0.7,
      max_tokens: 2048,
      top_p: 0.9,
    },
    thinking_level: 1,
    memory_context_window: 10,
  });
  const [providers, setProviders] = useState<Provider[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [testing, setTesting] = useState<string | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [providersRes, modelsRes] = await Promise.all([
        fetch(`${API_BASE_URL}/api/v1/models/providers`),
        fetch(`${API_BASE_URL}/api/v1/models`),
      ]);

      if (providersRes.ok) {
        const providersData = await providersRes.json();
        setProviders(providersData.providers);
        setSettings(prev => ({
          ...prev,
          provider: providersData.active_provider || 'ollama',
        }));
      }

      if (modelsRes.ok) {
        const modelsData = await modelsRes.json();
        setModels(modelsData);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const testProvider = async (providerType: string) => {
    setTesting(providerType);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/models/providers/${providerType}/test`);
      if (response.ok) {
        const data = await response.json();
        setProviders(prev => prev.map(p =>
          p.type === providerType ? { ...p, connected: data.connected } : p
        ));
      }
    } catch (error) {
      console.error('Error testing provider:', error);
    } finally {
      setTesting(null);
    }
  };

  const activateProvider = async (providerType: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/models/providers/${providerType}/activate`, {
        method: 'POST',
      });
      if (response.ok) {
        const data = await response.json();
        setSettings(prev => ({
          ...prev,
          provider: data.active_provider,
          model: { ...prev.model, name: data.model }
        }));
        setProviders(prev => prev.map(p => ({
          ...p,
          is_active: p.type === data.active_provider
        })));
      }
    } catch (error) {
      console.error('Error activating provider:', error);
    }
  };

  const updateSetting = (key: string, value: unknown) => {
    setSettings((prev) => {
      if (key.includes('.')) {
        const [parent, child] = key.split('.');
        return {
          ...prev,
          [parent]: {
            ...(prev[parent as keyof Settings] as Record<string, unknown>),
            [child]: value,
          },
        };
      }
      return { ...prev, [key]: value };
    });
  };

  const getProviderModels = (providerType: string) => {
    return models.filter(m => m.provider === providerType);
  };

  const getProviderDisplayName = (type: string) => {
    const names: Record<string, string> = {
      ollama: 'Ollama (Local)',
      openai: 'OpenAI',
      openrouter: 'OpenRouter',
      gemini: 'Google Gemini',
      groq: 'Groq',
      deepseek: 'DeepSeek',
      anthropic: 'Anthropic Claude',
    };
    return names[type] || type;
  };

  const getProviderIcon = (type: string) => {
    const icons: Record<string, string> = {
      ollama: '🦙',
      openai: '🤖',
      openrouter: '🌐',
      gemini: '💎',
      groq: '⚡',
      deepseek: '🔮',
      anthropic: '🧠',
    };
    return icons[type] || '🔗';
  };

  if (loading) {
    return (
      <div className={styles.container}>
        <div className={styles.loading}>Loading settings...</div>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>Settings</h1>
        <button
          className={`${styles.saveBtn} ${saving ? styles.saving : ''}`}
          onClick={() => {}}
          disabled={saving}
        >
          {saving ? 'Saving...' : saved ? 'Saved!' : 'Save Changes'}
        </button>
      </div>

      <div className={styles.sections}>
        {/* LLM Provider Selection */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>LLM Provider</h2>
          <p className={styles.sectionHint}>
            Select an AI provider for text generation. Ollama works offline on your Orange Pi 3B.
          </p>

          <div className={styles.providerGrid}>
            {providers.map((provider) => (
              <div
                key={provider.type}
                className={`${styles.providerCard} ${provider.is_active ? styles.active : ''} ${!provider.has_api_key ? styles.disabled : ''}`}
                onClick={() => provider.has_api_key && !provider.is_active && activateProvider(provider.type)}
              >
                <div className={styles.providerHeader}>
                  <span className={styles.providerIcon}>{getProviderIcon(provider.type)}</span>
                  <span className={styles.providerName}>{getProviderDisplayName(provider.type)}</span>
                </div>

                <div className={styles.providerInfo}>
                  <span className={styles.providerStatus}>
                    {provider.is_active ? '✓ Active' : provider.connected ? 'Available' : 'Offline'}
                  </span>
                </div>

                {!provider.has_api_key && (
                  <div className={styles.providerConfig}>
                    <span className={styles.configHint}>Configure API key in .env</span>
                  </div>
                )}

                {provider.has_api_key && !provider.is_active && (
                  <div className={styles.providerActions}>
                    <button
                      className={styles.testBtn}
                      onClick={(e) => {
                        e.stopPropagation();
                        testProvider(provider.type);
                      }}
                      disabled={testing === provider.type}
                    >
                      {testing === provider.type ? 'Testing...' : 'Test'}
                    </button>
                  </div>
                )}

                {provider.is_active && (
                  <div className={styles.providerActive}>
                    <span>Active</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>

        {/* Model Selection */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Model Configuration</h2>
          <div className={styles.field}>
            <label className={styles.label}>Active Model</label>
            <select
              className={styles.select}
              value={settings.model.name}
              onChange={(e) => updateSetting('model.name', e.target.value)}
            >
              {getProviderModels(settings.provider).length > 0 ? (
                getProviderModels(settings.provider).map((model) => (
                  <option key={model.name} value={model.name}>
                    {model.display_name} ({model.context_window?.toLocaleString()} ctx)
                  </option>
                ))
              ) : (
                <option value={settings.model.name}>{settings.model.name}</option>
              )}
            </select>
            <span className={styles.hint}>
              Models available for {getProviderDisplayName(settings.provider)}
            </span>
          </div>

          <div className={styles.field}>
            <label className={styles.label}>Temperature</label>
            <div className={styles.sliderField}>
              <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={settings.model.temperature}
                onChange={(e) => updateSetting('model.temperature', parseFloat(e.target.value))}
                className={styles.slider}
              />
              <span className={styles.sliderValue}>{settings.model.temperature}</span>
            </div>
            <span className={styles.hint}>Lower = more focused, Higher = more creative</span>
          </div>

          <div className={styles.field}>
            <label className={styles.label}>Max Tokens</label>
            <input
              type="number"
              className={styles.input}
              value={settings.model.max_tokens}
              onChange={(e) => updateSetting('model.max_tokens', parseInt(e.target.value))}
              min="256"
              max="32768"
            />
          </div>
        </section>

        {/* Thinking Configuration */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Thinking Configuration</h2>
          <div className={styles.field}>
            <label className={styles.label}>Default Thinking Level</label>
            <select
              className={styles.select}
              value={settings.thinking_level}
              onChange={(e) => updateSetting('thinking_level', parseInt(e.target.value))}
            >
              <option value={0}>Instant - No explicit reasoning</option>
              <option value={1}>Standard - Basic chain-of-thought</option>
              <option value={2}>Deep - Multi-step analysis</option>
              <option value={3}>Comprehensive - Self-verification</option>
            </select>
          </div>
        </section>

        {/* Memory Configuration */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Memory Configuration</h2>
          <div className={styles.field}>
            <label className={styles.label}>Context Window</label>
            <input
              type="number"
              className={styles.input}
              value={settings.memory_context_window}
              onChange={(e) => updateSetting('memory_context_window', parseInt(e.target.value))}
              min="5"
              max="50"
            />
            <span className={styles.hint}>Number of messages to keep in context</span>
          </div>
        </section>

        {/* Orange Pi Optimizations */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Orange Pi 3B Optimizations</h2>
          <div className={styles.optimizationInfo}>
            <p>Current configuration optimized for Orange Pi 3B (8GB RAM):</p>
            <ul>
              <li>Max Workers: 2</li>
              <li>Max Concurrent Requests: 4</li>
              <li>Request Timeout: 120s</li>
              <li>Cache Enabled: true</li>
              <li>Ollama Keep Alive: 300s</li>
            </ul>
            <p className={styles.hint}>Adjust these in the backend .env file for fine-tuning.</p>
          </div>
        </section>

        {/* About */}
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>About</h2>
          <div className={styles.about}>
            <div className={styles.aboutItem}>
              <span className={styles.aboutLabel}>Version</span>
              <span className={styles.aboutValue}>1.0.0</span>
            </div>
            <div className={styles.aboutItem}>
              <span className={styles.aboutLabel}>API Version</span>
              <span className={styles.aboutValue}>v1</span>
            </div>
            <div className={styles.aboutItem}>
              <span className={styles.aboutLabel}>Framework</span>
              <span className={styles.aboutValue}>NexusMind</span>
            </div>
            <div className={styles.aboutItem}>
              <span className={styles.aboutLabel}>Active Provider</span>
              <span className={styles.aboutValue}>{getProviderDisplayName(settings.provider)}</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};
