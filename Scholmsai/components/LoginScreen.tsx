import React, { useState } from 'react';
import { User, Role } from '../types';
import { APP_LOGO_AVATAR } from '../constants';
import { SparklesIcon, CheckCircleIcon } from './icons';

interface LoginScreenProps {
  users: User[];
  onLogin: (user: User) => void;
  onRegister: (newUser: Omit<User, 'id' | 'enrolledCourseIds'>) => { success: boolean, message: string };
}

const LoginScreen: React.FC<LoginScreenProps> = ({ users, onLogin, onRegister }) => {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [formError, setFormError] = useState('');

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError('');
    const user = users.find(u => u.username.toLowerCase() === username.toLowerCase());
    if (user && user.password === password) {
      onLogin(user);
    } else {
      setFormError('Identity not verified. Check credentials.');
    }
  };

  const handleRegister = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError('');
    const result = onRegister({ 
      name: `${name} (${Role.Student})`, 
      username, 
      password, 
      role: Role.Student 
    });
    if (!result.success) setFormError(result.message);
  };

  const inputClasses = "w-full px-6 py-4 glass-input rounded-2xl outline-none transition-all font-bold placeholder-emerald-400 text-slate-950 dark:text-white";
  const buttonClasses = "w-full py-5 bg-emerald-600/90 hover:bg-emerald-600 text-white rounded-2xl font-black uppercase tracking-widest text-sm transition-all shadow-xl shadow-emerald-600/20 active:scale-95 backdrop-blur-sm border border-white/10";

  return (
    <div className="min-h-screen flex bg-emerald-50 dark:bg-emerald-950 transition-colors duration-500 overflow-hidden">
      
      {/* Background Decor */}
      <div className="absolute top-0 right-0 w-[800px] h-[800px] bg-emerald-600/5 blur-[150px] rounded-full translate-x-1/2 -translate-y-1/2"></div>
      <div className="absolute bottom-0 left-0 w-[600px] h-[600px] bg-rose-600/5 blur-[120px] rounded-full -translate-x-1/2 translate-y-1/2"></div>

      {/* Main Container */}
      <div className="w-full flex items-center justify-center p-6 relative z-10">
        <div className="w-full max-w-lg space-y-10 animate-fade-in-up">
          
          <div className="text-center space-y-4">
             <div className="w-20 h-20 bg-emerald-600 rounded-[2rem] mx-auto flex items-center justify-center shadow-2xl shadow-emerald-600/30 animate-float">
                <SparklesIcon className="text-white w-10 h-10" />
             </div>
             <h2 className="text-4xl font-black tracking-tight text-emerald-900 dark:text-white">
               {isRegistering ? 'Create Account' : 'Welcome Back'}
             </h2>
             <p className="text-emerald-600/60 dark:text-emerald-400 font-bold uppercase tracking-widest text-[10px]">
               {isRegistering ? 'Join the emerald revolution' : 'Your learning journey continues'}
             </p>
          </div>

          <div className="glass p-10 rounded-[3rem] shadow-2xl">
            <form onSubmit={isRegistering ? handleRegister : handleLogin} className="space-y-6">
              {isRegistering && (
                <div className="space-y-2">
                  <label className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-600 dark:text-emerald-400 ml-4">Full Name</label>
                  <input 
                    type="text" 
                    required 
                    value={name} 
                    onChange={e => setName(e.target.value)} 
                    className={inputClasses}
                    placeholder="John Doe"
                  />
                </div>
              )}
              
              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-600 dark:text-emerald-400 ml-4">Username</label>
                <input 
                  type="text" 
                  required 
                  value={username} 
                  onChange={e => setUsername(e.target.value)} 
                  className={inputClasses}
                  placeholder="Enter username"
                />
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-600 dark:text-emerald-400 ml-4">Password</label>
                <input 
                  type="password" 
                  required 
                  value={password} 
                  onChange={e => setPassword(e.target.value)} 
                  className={inputClasses}
                  placeholder="••••••••"
                />
              </div>
              
              {formError && (
                <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-2xl text-rose-500 text-xs font-black text-center uppercase tracking-widest backdrop-blur-sm">
                  {formError}
                </div>
              )}
              
              <button 
                type="submit" 
                className={buttonClasses}
              >
                {isRegistering ? 'Initialize Account' : 'Access System'}
              </button>
            </form>
          </div>
          
          <div className="text-center">
            <button 
              onClick={() => setIsRegistering(!isRegistering)} 
              className="text-xs font-black uppercase tracking-widest text-emerald-600 dark:text-emerald-400 hover:text-rose-600 transition-colors"
            >
              {isRegistering ? 'Already have an account? Sign In' : "Don't have an account? Register Now"}
            </button>
          </div>

          {/* Social Proof */}
          <div className="pt-10 flex items-center justify-center space-x-8 opacity-40">
             <div className="flex items-center space-x-2 font-black text-[10px] uppercase tracking-widest text-emerald-900 dark:text-emerald-100"><CheckCircleIcon className="w-4 h-4 text-emerald-600"/> <span>GDPR Compliant</span></div>
             <div className="flex items-center space-x-2 font-black text-[10px] uppercase tracking-widest text-emerald-900 dark:text-emerald-100"><CheckCircleIcon className="w-4 h-4 text-emerald-600"/> <span>256-bit AES</span></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginScreen;