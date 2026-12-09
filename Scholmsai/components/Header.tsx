import React from 'react';
import { User, Role } from '../types';
import { LogoutIcon, AdjustmentsIcon, SunIcon, MoonIcon, UserGroupIcon } from './icons';
import { TRADITIONAL_USER_AVATAR, APP_LOGO_AVATAR } from '../constants';

interface HeaderProps {
  user: User;
  onLogout: () => void;
  onShowProfile: () => void;
  onShowPreferences: () => void;
  darkMode: boolean;
  onToggleDarkMode: () => void;
  serverStatus: 'online' | 'offline';
}

const Header: React.FC<HeaderProps> = ({ user, onLogout, onShowProfile, onShowPreferences, darkMode, onToggleDarkMode, serverStatus }) => {
  return (
    <header className="bg-white/80 dark:bg-emerald-900/80 backdrop-blur-xl sticky top-0 z-50 transition-all duration-300 border-b border-emerald-200/50 dark:border-emerald-700/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          <div className="flex items-center space-x-3 cursor-pointer group" onClick={onShowProfile}>
            <div className="relative">
              <div className="absolute -inset-1 bg-emerald-500 rounded-full blur opacity-25 group-hover:opacity-50 transition duration-300"></div>
              <img src={APP_LOGO_AVATAR} alt="Smart LMS Logo" className="relative h-10 w-10 object-contain transform group-hover:scale-110 transition duration-300" />
            </div>
            <h1 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white tracking-tighter">
              Smart<span className="text-emerald-600 dark:text-emerald-400">LMS</span>
            </h1>
          </div>

          <div className="flex items-center space-x-2 sm:space-x-4">
             <div 
               className={`flex items-center space-x-2 px-4 py-1.5 rounded-full text-[10px] uppercase tracking-widest font-black border transition-all duration-500 ${
                 serverStatus === 'online' 
                   ? 'bg-emerald-50 text-emerald-700 border-emerald-100 dark:bg-emerald-900/20 dark:text-emerald-400 dark:border-emerald-800' 
                   : 'bg-gray-100 text-gray-600 border-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:border-gray-700'
               }`}
             >
                <span className={`w-2 h-2 rounded-full ${serverStatus === 'online' ? 'bg-emerald-500 animate-pulse shadow-[0_0_8px_rgba(16,185,129,0.6)]' : 'bg-gray-400'}`}></span>
                <span className="hidden md:inline">{serverStatus === 'online' ? 'Cloud Sync' : 'Offline'}</span>
             </div>

             <div className="flex items-center bg-gray-100/50 dark:bg-emerald-800/50 p-1 rounded-2xl border border-emerald-200/30 dark:border-emerald-600/30">
               <button
                onClick={onToggleDarkMode}
                className="p-2 rounded-xl text-emerald-600 dark:text-emerald-400 hover:bg-white dark:hover:bg-emerald-700 focus:outline-none transition-all shadow-none hover:shadow-sm"
                title={darkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
              >
                {darkMode ? <SunIcon className="h-5 w-5" /> : <MoonIcon className="h-5 w-5" />}
              </button>

               {user.role === Role.Student && (
                   <button
                    onClick={onShowPreferences}
                    className="p-2 rounded-xl text-emerald-600 dark:text-emerald-400 hover:bg-white dark:hover:bg-emerald-700 focus:outline-none transition-all"
                    title="AI Learning Preferences"
                  >
                    <AdjustmentsIcon className="h-5 w-5" />
                  </button>
               )}
            </div>
            
            <div 
              className="flex items-center space-x-3 pl-2 sm:pl-4 border-l border-emerald-200 dark:border-emerald-700 cursor-pointer group"
              onClick={onShowProfile}
            >
              <div className="text-right hidden sm:block">
                <p className="text-sm font-bold text-slate-900 dark:text-white leading-tight group-hover:text-emerald-600 transition-colors">{user.displayName || user.name.split(' (')[0]}</p>
                <p className="text-[10px] text-emerald-500 dark:text-emerald-500 font-bold uppercase tracking-wider">{user.role}</p>
              </div>
              <div className="relative">
                <div className="absolute -inset-0.5 bg-emerald-500 rounded-full opacity-0 group-hover:opacity-40 transition duration-300"></div>
                <img 
                  src={user.profilePicture || TRADITIONAL_USER_AVATAR}
                  alt={user.name} 
                  className="relative h-10 w-10 rounded-full object-cover border-2 border-white dark:border-emerald-800 shadow-sm transition-all"
                />
              </div>
            </div>

            <button
              onClick={onLogout}
              className="p-2.5 rounded-xl text-gray-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-900/20 dark:hover:text-rose-400 transition-all group"
              title="Logout"
            >
              <LogoutIcon className="h-5 w-5 group-hover:scale-110 transition-transform" />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;