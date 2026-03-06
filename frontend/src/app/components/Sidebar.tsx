import { Activity, FileText, History, Settings, User, LogOut, ChevronsLeft, ChevronsRight } from 'lucide-react';

interface SidebarProps {
  currentScreen: 'workspace' | 'history';
  onNavigate: (screen: 'workspace' | 'history') => void;
  onLogout: () => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

export function Sidebar({ currentScreen, onNavigate, onLogout, collapsed, onToggleCollapse }: SidebarProps) {
  const navItems = [
    { id: 'workspace' as const, label: 'New Analysis', icon: FileText },
    { id: 'history' as const, label: 'History', icon: History },
  ];

  return (
    <div className={`${collapsed ? 'w-[72px]' : 'w-[260px]'} shrink-0 h-screen flex flex-col bg-sidebar-gradient transition-all duration-300 relative`}>
      {/* Collapse Toggle */}
      <button
        onClick={onToggleCollapse}
        className="absolute -right-3 top-7 z-10 w-6 h-6 rounded-full bg-slate-700 border border-slate-600 flex items-center justify-center text-slate-300 hover:bg-blue-600 hover:text-white hover:border-blue-500 transition-all duration-200 shadow-lg"
        aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        {collapsed ? <ChevronsRight size={14} /> : <ChevronsLeft size={14} />}
      </button>

      {/* Logo */}
      <div className={`${collapsed ? 'p-4 flex justify-center' : 'p-6'}`}>
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-blue-500 shadow-glow-sm shrink-0">
            <Activity size={22} strokeWidth={2.5} className="text-white" />
          </div>
          {!collapsed && (
            <div className="overflow-hidden">
              <h1 className="text-lg font-semibold text-white tracking-tight whitespace-nowrap">RadiologyAI</h1>
              <p className="text-[11px] text-blue-400 font-medium tracking-wide uppercase whitespace-nowrap">VLM Powered</p>
            </div>
          )}
        </div>
      </div>

      {/* Navigation */}
      <nav className={`flex-1 ${collapsed ? 'p-2' : 'p-3'} mt-2 space-y-1`}>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentScreen === item.id;
          
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              title={collapsed ? item.label : undefined}
              className={`w-full flex items-center ${collapsed ? 'justify-center px-0' : 'px-4'} gap-3 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-blue-600/90 text-white shadow-glow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <Icon size={19} strokeWidth={isActive ? 2.2 : 1.8} className="shrink-0" />
              {!collapsed && <span>{item.label}</span>}
              {!collapsed && isActive && (
                <div className="ml-auto w-1.5 h-1.5 rounded-full bg-white" />
              )}
            </button>
          );
        })}
      </nav>

      {/* Settings */}
      <div className={`${collapsed ? 'px-2' : 'px-3'} mb-2`}>
        <button
          title={collapsed ? 'Settings' : undefined}
          className={`w-full flex items-center ${collapsed ? 'justify-center px-0' : 'px-4'} gap-3 py-3 rounded-xl text-sm font-medium text-slate-400 hover:text-white hover:bg-white/5 transition-all duration-200`}
        >
          <Settings size={19} strokeWidth={1.8} className="shrink-0" />
          {!collapsed && <span>Settings</span>}
        </button>
      </div>

      {/* User Profile */}
      <div className={`${collapsed ? 'p-2' : 'p-3'} border-t border-white/10 ${collapsed ? 'mx-1' : 'mx-3'}`}>
        <div className={`flex items-center ${collapsed ? 'justify-center p-2' : 'gap-3 p-3'} rounded-xl bg-white/5 mb-2 backdrop-blur-sm`}>
          <div className="w-9 h-9 rounded-full flex items-center justify-center bg-gradient-to-br from-blue-500 to-cyan-400 shrink-0">
            <User size={18} className="text-white" />
          </div>
          {!collapsed && (
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-white truncate">Dr. Sarah Chen</p>
              <p className="text-[11px] text-blue-400">Radiologist</p>
            </div>
          )}
        </div>
        
        <button
          onClick={onLogout}
          title={collapsed ? 'Logout' : undefined}
          className={`w-full flex items-center ${collapsed ? 'justify-center px-0' : 'px-4'} gap-2 py-2.5 rounded-lg text-sm text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-all duration-200`}
        >
          <LogOut size={17} className="shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>
    </div>
  );
}
