import React from 'react';
import { AppLayout } from './components/layout';
import { ChatInterface } from './components/chat';
import { MemoryPage } from './components/memory';
import { SkillsPage } from './components/skills';
import { MetricsPage } from './components/metrics';
import { SettingsPage } from './components/settings';
import { useAppContext } from './components/layout/AppLayout';
import './styles/globals.css';

const PageContent: React.FC = () => {
  const { currentPage } = useAppContext();

  switch (currentPage) {
    case 'chat':
      return <ChatInterface />;
    case 'memory':
      return <MemoryPage />;
    case 'skills':
      return <SkillsPage />;
    case 'metrics':
      return <MetricsPage />;
    case 'settings':
      return <SettingsPage />;
    default:
      return <ChatInterface />;
  }
};

const App: React.FC = () => {
  return (
    <AppLayout>
      <PageContent />
    </AppLayout>
  );
};

export default App;
