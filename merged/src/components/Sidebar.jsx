import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';

const Sidebar = ({ collapsed, onToggle }) => {
  const navigate = useNavigate();

  const handleNewChat = () => {
    // This will be handled in the AI Assistant page by checking navigation state
    navigate('/assistant', { state: { newChat: true } });
  };

  const handleLogout = () => {
    localStorage.removeItem('hr_token');
    navigate('/login');
  };

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <span className="sidebar-logo">🤖 HR Platform</span>
        <button className="sidebar-toggle" onClick={onToggle}>
          {collapsed ? '»' : '«'}
        </button>
      </div>

      <nav className="sidebar-menu">
        <NavLink to="/assistant" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
          <span className="sidebar-item-icon">💬</span>
          <span className="sidebar-item-text">AI HR Assistant</span>
        </NavLink>
        <NavLink to="/dashboard" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
          <span className="sidebar-item-icon">📊</span>
          <span className="sidebar-item-text">Dashboard</span>
        </NavLink>
        <NavLink to="/jobs" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
          <span className="sidebar-item-icon">💼</span>
          <span className="sidebar-item-text">Jobs</span>
        </NavLink>
        <NavLink to="/candidates" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
          <span className="sidebar-item-icon">👥</span>
          <span className="sidebar-item-text">Candidates</span>
        </NavLink>
        <NavLink to="/analytics" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
          <span className="sidebar-item-icon">📈</span>
          <span className="sidebar-item-text">Analytics</span>
        </NavLink>

        <div className="sidebar-section-title">Actions</div>
        <div className="sidebar-item" onClick={handleNewChat}>
          <span className="sidebar-item-icon">➕</span>
          <span className="sidebar-item-text">New Chat</span>
        </div>
      </nav>

      <div className="sidebar-footer">
        <button className="new-chat-btn" onClick={handleNewChat}>
          + New Chat
        </button>
        <div className="sidebar-item" onClick={handleLogout}>
          <span className="sidebar-item-icon">🚪</span>
          <span className="sidebar-item-text">Logout</span>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;