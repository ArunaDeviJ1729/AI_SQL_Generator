import React, { useState, useEffect } from 'react';
import { Navbar, NavTabId } from './components/layout/Navbar';
import { Footer } from './components/common/Footer';
import { HomePage } from './pages/HomePage';
import { SchemaExplorerPage } from './pages/SchemaExplorerPage';
import { DataPage } from './pages/DataPage';
import { ConnectionsPage } from './pages/ConnectionsPage';
import { HistoryPage } from './pages/HistoryPage';
import { BenchmarkPage } from './pages/BenchmarkPage';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<NavTabId>('copilot');
  const [replayedPrompt, setReplayedPrompt] = useState<string>('');
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('app_theme');
    return saved === 'light' ? 'light' : 'dark';
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
      root.classList.remove('light');
    } else {
      root.classList.add('light');
      root.classList.remove('dark');
    }
    localStorage.setItem('app_theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const handleReplayQuery = (prompt: string) => {
    setReplayedPrompt(prompt);
    setActiveTab('copilot');
  };

  return (
    <div className="min-h-screen flex flex-col selection:bg-indigo-500 selection:text-white transition-colors duration-200">
      {/* Top Navigation Header */}
      <Navbar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      {/* Main Multi-Page Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'copilot' && <HomePage initialPrompt={replayedPrompt} />}
        {activeTab === 'schema' && <SchemaExplorerPage />}
        {activeTab === 'data' && <DataPage />}
        {activeTab === 'connections' && <ConnectionsPage />}
        {activeTab === 'history' && <HistoryPage onReplayQuery={handleReplayQuery} />}
        {activeTab === 'benchmark' && <BenchmarkPage />}
      </main>

      {/* Footer */}
      <Footer />
    </div>
  );
};

export default App;
