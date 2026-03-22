import React, { useState, createContext, useContext, ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { StatusBar } from './StatusBar';
import styles from './AppLayout.module.css';

interface AppContextType {
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (collapsed: boolean) => void;
  currentPage: string;
  setCurrentPage: (page: string) => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const useAppContext = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useAppContext must be used within AppProvider');
  }
  return context;
};

interface AppLayoutProps {
  children: ReactNode;
}

export const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [currentPage, setCurrentPage] = useState('chat');

  const toggleSidebar = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  return (
    <AppContext.Provider
      value={{
        sidebarCollapsed,
        setSidebarCollapsed,
        currentPage,
        setCurrentPage,
      }}
    >
      <div className={styles.container}>
        <Sidebar collapsed={sidebarCollapsed} onToggle={toggleSidebar} />
        <div
          className={`${styles.mainArea} ${sidebarCollapsed ? styles.expanded : ''}`}
        >
          <Header onMenuClick={toggleSidebar} />
          <main className={styles.content}>{children}</main>
          <StatusBar />
        </div>
      </div>
    </AppContext.Provider>
  );
};
