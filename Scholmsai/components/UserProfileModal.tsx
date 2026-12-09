import React, { useState, useMemo } from 'react';
import { User, Course, Progress, Role } from '../types';
import { XCircleIcon, PencilIcon, CheckCircleIcon, AcademicCapIcon, TrophyIcon, StarIcon, BookOpenIcon, ServerIcon, AwardIcon, ChatBubbleLeftRightIcon } from './icons';
import { TRADITIONAL_USER_AVATAR } from '../constants';

interface UserProfileModalProps {
  user: User;
  allCourses: Course[];
  userProgress: Progress[];
  onClose: () => void;
  onUpdateUser: (updatedUser: User) => void;
}

const UserProfileModal: React.FC<UserProfileModalProps> = ({ user, allCourses, userProgress, onClose, onUpdateUser }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'courses' | 'progress' | 'settings'>('overview');
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  const isStudent = user.role === Role.Student;
  const isInstructor = user.role === Role.Instructor;
  const isAdmin = user.role === Role.Admin;

  const [formData, setFormData] = useState({
      displayName: user.displayName || user.name.split(' (')[0],
      bio: user.bio || '',
      contactEmail: user.contactEmail || '',
      profilePicture: user.profilePicture || TRADITIONAL_USER_AVATAR,
      coverPhoto: user.coverPhoto || '',
      socialLinks: {
          twitter: user.socialLinks?.twitter || '',
          linkedin: user.socialLinks?.linkedin || '',
          github: user.socialLinks?.github || '',
          website: user.socialLinks?.website || ''
      }
  });

  const stats = useMemo(() => {
    if (isStudent) {
        const enrolledCount = user.enrolledCourseIds.length;
        let totalLessonsCompleted = 0;
        let totalQuizScore = 0;
        let quizCount = 0;
        let certificatesEarned = 0;

        userProgress.forEach(p => {
            totalLessonsCompleted += p.completedLessons.length;
            const scores = Object.values(p.quizScores || {}) as number[];
            if (scores.length > 0) {
                totalQuizScore += scores.reduce((a, b) => a + b, 0);
                quizCount += scores.length;
            }
            const course = allCourses.find(c => c.id === p.courseId);
            if (course && course.lessons.length > 0 && p.completedLessons.length === course.lessons.length) {
                certificatesEarned++;
            }
        });

        const avgScore = quizCount > 0 ? Math.round(totalQuizScore / quizCount) : 0;
        const totalPoints = (totalLessonsCompleted * 10) + avgScore;

        return { enrolledCount, totalLessonsCompleted, avgScore, totalPoints, certificatesEarned };
    } else if (isInstructor) {
        const coursesTaught = allCourses.filter(c => c.instructorIds.includes(user.id));
        const courseCount = coursesTaught.length;
        
        let totalRating = 0;
        let reviewCount = 0;
        coursesTaught.forEach(c => {
            if (c.reviews) {
                reviewCount += c.reviews.length;
                totalRating += c.reviews.reduce((sum, r) => sum + r.rating, 0);
            }
        });
        const avgRating = reviewCount > 0 ? (totalRating / reviewCount).toFixed(1) : "N/A";

        return { courseCount, reviewCount, avgRating, coursesTaught };
    } else {
        return { courseCount: allCourses.length };
    }
  }, [user, userProgress, allCourses, isStudent, isInstructor]);

  const relevantCourses = useMemo(() => {
      if (isStudent) return allCourses.filter(c => user.enrolledCourseIds.includes(c.id));
      if (isInstructor) return allCourses.filter(c => c.instructorIds.includes(user.id));
      return allCourses;
  }, [isStudent, isInstructor, user, allCourses]);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>, section?: string) => {
      const { name, value } = e.target;
      if (section === 'socialLinks') {
          setFormData(prev => ({
              ...prev,
              socialLinks: { ...prev.socialLinks, [name]: value }
          }));
      } else {
          setFormData(prev => ({ ...prev, [name]: value }));
      }
  };

  const handleSave = () => {
      setIsSaving(true);
      setTimeout(() => {
          onUpdateUser({
              ...user,
              ...formData
          });
          setIsSaving(false);
          setIsEditing(false);
          setActiveTab('overview');
      }, 800);
  };

  const TabButton = ({ id, label }: { id: typeof activeTab, label: string }) => (
      <button
          onClick={() => setActiveTab(id)}
          className={`relative px-8 py-3 text-xs font-black uppercase tracking-widest rounded-full transition-all duration-300 z-10 focus:outline-none ${
              activeTab === id 
              ? 'text-white bg-emerald-600 shadow-xl shadow-emerald-600/30 transform scale-105 border border-white/10' 
              : 'text-emerald-700/60 dark:text-emerald-400/60 hover:bg-white/50 dark:hover:bg-white/5 hover:text-emerald-600 hover:shadow-md'
          }`}
      >
          {label}
      </button>
  );

  return (
    <div className="fixed inset-0 bg-gray-900/60 backdrop-blur-md flex items-center justify-center z-50 px-4 pb-4 pt-8 overflow-y-auto transition-all">
      <div className="glass rounded-[3.5rem] shadow-2xl w-full max-w-5xl overflow-hidden flex flex-col animate-scale-in my-auto border border-white/20">
        
        <div className="relative h-72 w-full overflow-hidden group">
            <div className={`absolute inset-0 bg-gradient-to-r transition-colors duration-700 ${
                isInstructor ? 'from-emerald-800 to-teal-600' : 
                isAdmin ? 'from-gray-800 to-gray-950' : 
                'from-emerald-600 via-emerald-800 to-rose-600'
            }`}></div>
            
            {formData.coverPhoto && (
                <img src={formData.coverPhoto} alt="Cover" className="absolute inset-0 w-full h-full object-cover opacity-50 group-hover:opacity-70 transition-opacity duration-1000 mix-blend-overlay" />
            )}
            
            <div className="absolute inset-0 bg-gradient-to-t from-emerald-50 dark:from-slate-900 via-transparent to-transparent opacity-90"></div>
            
            <button onClick={onClose} className="absolute top-8 right-8 bg-black/20 hover:bg-black/40 text-white p-3 rounded-full backdrop-blur-md transition-all border border-white/10 z-20 hover:rotate-90">
                <XCircleIcon className="w-8 h-8" />
            </button>
        </div>

        <div className="relative px-12 -mt-28 pb-10 z-10">
            <div className="flex flex-col md:flex-row items-end mb-10 gap-8">
                <div className="relative group">
                    <div className="absolute -inset-1 bg-gradient-to-br from-emerald-400 to-emerald-600 rounded-[2.5rem] opacity-60 blur-lg group-hover:opacity-100 transition-opacity"></div>
                    <img 
                        src={formData.profilePicture} 
                        alt="Profile" 
                        className="relative w-48 h-48 rounded-[2.5rem] border-[8px] border-emerald-50 dark:border-slate-900 object-cover shadow-2xl bg-white/20 backdrop-blur-sm"
                    />
                    {isEditing && (
                        <div className="absolute inset-0 flex items-center justify-center bg-black/60 rounded-[2.5rem] cursor-pointer opacity-0 group-hover:opacity-100 transition-all backdrop-blur-md z-10 border-4 border-emerald-500">
                            <PencilIcon className="w-12 h-12 text-white drop-shadow-xl" />
                        </div>
                    )}
                </div>

                <div className="flex-1 text-center md:text-left mb-2">
                    <h2 className="text-5xl font-black text-emerald-950 dark:text-white tracking-tight flex items-center justify-center md:justify-start gap-4 drop-shadow-sm">
                        {formData.displayName}
                        {isAdmin && <CheckCircleIcon className="w-8 h-8 text-emerald-500 bg-white/50 dark:bg-white/5 rounded-full p-1 border border-white/20 shadow-sm" />}
                    </h2>
                    <p className="text-emerald-600 dark:text-emerald-400/80 font-black uppercase tracking-[0.3em] text-xs mt-3 bg-emerald-500/5 px-4 py-1.5 rounded-full w-fit mx-auto md:mx-0 border border-emerald-500/10">@{user.username}</p>
                </div>

                <div className="flex gap-4 mb-2">
                    {!isEditing ? (
                        <button 
                            onClick={() => { setActiveTab('settings'); setIsEditing(true); }} 
                            className="flex items-center px-8 py-4 glass text-xs font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-300 hover:bg-white dark:hover:bg-white/10 transition-all shadow-xl active:scale-95 border border-white/20"
                        >
                            <PencilIcon className="w-4 h-4 mr-3" />
                            Modify Identity
                        </button>
                    ) : (
                        <button 
                            onClick={handleSave}
                            disabled={isSaving}
                            className="flex items-center px-10 py-4 bg-emerald-600 text-white rounded-2xl text-xs font-black uppercase tracking-widest hover:bg-emerald-700 transition-all shadow-2xl shadow-emerald-600/20 active:scale-95 disabled:opacity-50 border border-white/10"
                        >
                            {isSaving ? <span className="animate-spin mr-3">⏳</span> : <CheckCircleIcon className="w-4 h-4 mr-3" />}
                            Sync Profile
                        </button>
                    )}
                </div>
            </div>

            <div className="flex justify-center md:justify-start space-x-3 glass p-2 rounded-full w-fit backdrop-blur-xl border border-white/20 shadow-inner">
                 <TabButton id="overview" label="Insight" />
                 <TabButton id="courses" label="Curriculum" />
                 {!isAdmin && <TabButton id="progress" label="History" />}
                 <TabButton id="settings" label="System" />
            </div>
        </div>

        <div 
            key={activeTab} 
            className="px-12 py-10 bg-transparent min-h-[450px] max-h-[60vh] overflow-y-auto custom-scrollbar animate-fade-in transition-all"
        >
            {activeTab === 'overview' && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
                    <div className="md:col-span-2 space-y-8">
                        <div className="glass p-10 rounded-[3rem] shadow-inner relative overflow-hidden transition-all hover:shadow-2xl duration-500 group">
                            <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/5 rounded-full blur-3xl -mr-10 -mt-10 group-hover:scale-150 transition-transform duration-700"></div>
                            <h3 className="text-xs font-black text-emerald-500 uppercase tracking-[0.4em] mb-6 flex items-center">
                                <span className="w-8 h-1 bg-emerald-500 rounded-full mr-4"></span>
                                User Dossier
                            </h3>
                            <p className="text-slate-900 dark:text-emerald-100/90 leading-relaxed text-2xl font-bold italic opacity-80 group-hover:opacity-100 transition-opacity">
                                {formData.bio || <span className="opacity-30">No cognitive profile generated yet. Specify your background in Settings.</span>}
                            </p>
                            
                            <div className="mt-12 grid grid-cols-1 sm:grid-cols-2 gap-6">
                                <div className="glass p-6 rounded-[2rem] border border-white/40 dark:border-white/10 shadow-sm transition-all hover:shadow-md">
                                    <span className="text-[10px] font-black text-emerald-500 uppercase tracking-widest block mb-2 opacity-60">System Endpoint</span>
                                    <p className="text-slate-950 dark:text-emerald-50 font-black truncate text-lg" title={formData.contactEmail}>{formData.contactEmail || "Offline"}</p>
                                </div>
                                {isStudent && (
                                    <div className="glass p-6 rounded-[2rem] border border-white/40 dark:border-white/10 shadow-sm transition-all hover:shadow-md">
                                        <span className="text-[10px] font-black text-emerald-500 uppercase tracking-widest block mb-2 opacity-60">Neural Pathway</span>
                                        <p className="text-slate-950 dark:text-emerald-50 font-black text-lg uppercase tracking-wider">{user.preferences?.learningStyle || "Standard"}</p>
                                    </div>
                                )}
                            </div>
                        </div>

                        <div className="glass p-10 rounded-[3rem] shadow-sm transition-all hover:shadow-xl duration-500">
                            <h3 className="text-xs font-black text-emerald-500 uppercase tracking-[0.4em] mb-8">Social Connectors</h3>
                            <div className="flex flex-wrap gap-4">
                                {[
                                    { id: 'website', icon: '🌐', label: 'Matrix', val: formData.socialLinks.website },
                                    { id: 'linkedin', icon: 'in', label: 'Link', val: formData.socialLinks.linkedin, color: 'text-blue-500' },
                                    { id: 'twitter', icon: 'tw', label: 'Signal', val: formData.socialLinks.twitter, color: 'text-sky-400' },
                                    { id: 'github', icon: 'git', label: 'Source', val: formData.socialLinks.github, color: 'text-gray-900 dark:text-white' }
                                ].map(link => link.val && (
                                    <a key={link.id} href={link.val} target="_blank" rel="noreferrer" className="px-6 py-3 glass rounded-2xl text-xs font-black uppercase tracking-widest hover:bg-emerald-600 hover:text-white transition-all transform hover:-translate-y-2 hover:shadow-2xl flex items-center group">
                                        <span className={`mr-3 text-lg font-black ${link.color || 'text-emerald-600 group-hover:text-white'}`}>{link.icon}</span>
                                        {link.label}
                                    </a>
                                ))}
                                {!formData.socialLinks.website && !formData.socialLinks.linkedin && !formData.socialLinks.twitter && !formData.socialLinks.github && (
                                    <p className="text-xs font-black uppercase tracking-widest text-emerald-300 opacity-50">No connectors established...</p>
                                )}
                            </div>
                        </div>
                    </div>

                    <div className="space-y-8">
                        <div className={`p-10 rounded-[3.5rem] shadow-2xl text-white transform transition-all duration-500 hover:scale-105 hover:rotate-1 bg-gradient-to-br border border-white/20 relative overflow-hidden group ${
                            isInstructor ? 'from-emerald-600 to-emerald-900' : 
                            isAdmin ? 'from-slate-800 to-slate-950' : 
                            'from-emerald-700 via-emerald-900 to-rose-900'
                        }`}>
                             <div className="absolute -bottom-10 -right-10 w-40 h-40 bg-white/5 rounded-full blur-3xl group-hover:scale-150 transition-transform"></div>
                             <div className="flex items-center justify-between mb-8">
                                 <h3 className="font-black text-xs tracking-[0.3em] uppercase text-white/60">
                                     {isInstructor ? 'Rating Index' : isAdmin ? 'Access: S-Tier' : 'Mastery Rank'}
                                 </h3>
                                 <div className="bg-white/10 p-3 rounded-2xl backdrop-blur-md shadow-inner border border-white/10">
                                     {isInstructor ? <StarIcon solid className="w-8 h-8 text-yellow-300 animate-pulse" /> :
                                      isAdmin ? <ServerIcon className="w-8 h-8 text-white animate-float" /> :
                                      <TrophyIcon className="w-8 h-8 text-yellow-300 animate-bounce-slow" />}
                                 </div>
                             </div>
                             
                             <p className="text-8xl font-black tracking-tighter drop-shadow-2xl">
                                 {isInstructor ? (stats as any).avgRating : isAdmin ? 'ROOT' : (stats as any).totalPoints}
                             </p>
                             
                             <div className="mt-8 flex items-center gap-3">
                                <div className="h-1.5 flex-1 bg-white/10 rounded-full overflow-hidden">
                                    <div className="h-full bg-emerald-400 w-4/5 rounded-full shadow-[0_0_10px_#10b981]"></div>
                                </div>
                                <p className="text-white/70 text-[10px] font-black uppercase tracking-widest">
                                    {isInstructor ? 'Verified' : isAdmin ? 'Authorized' : 'Elite'}
                                </p>
                             </div>
                        </div>

                         <div className="glass p-8 rounded-[3rem] shadow-inner border border-white/10">
                             <h3 className="font-black text-emerald-950 dark:text-white mb-8 text-xs uppercase tracking-[0.3em] px-2">Neural Telemetry</h3>
                             <div className="space-y-4">
                                 {isStudent && [
                                     { icon: <AcademicCapIcon className="w-5 h-5" />, label: 'Modules', val: (stats as any).enrolledCount, color: 'text-emerald-500', bg: 'bg-emerald-500/10' },
                                     { icon: <CheckCircleIcon className="w-5 h-5" />, label: 'Passed', val: (stats as any).totalLessonsCompleted, color: 'text-emerald-500', bg: 'bg-emerald-500/10' },
                                     { icon: <StarIcon solid className="w-5 h-5" />, label: 'Accuracy', val: (stats as any).avgScore + '%', color: 'text-rose-500', bg: 'bg-rose-500/10' }
                                 ].map((stat, i) => (
                                    <div key={i} className="flex justify-between items-center p-5 glass rounded-2xl hover:bg-white dark:hover:bg-white/5 transition-all shadow-sm border border-white/20">
                                        <div className="flex items-center space-x-4">
                                            <div className={`${stat.bg} ${stat.color} p-3 rounded-xl shadow-inner`}>{stat.icon}</div>
                                            <span className="text-emerald-700/60 dark:text-emerald-400/60 font-black uppercase tracking-widest text-[9px]">{stat.label}</span>
                                        </div>
                                        <span className="font-black text-slate-950 dark:text-white text-xl">{stat.val}</span>
                                    </div>
                                 ))}
                             </div>
                         </div>
                    </div>
                </div>
            )}

            {activeTab === 'settings' && (
                <div className="animate-fade-in max-w-4xl mx-auto pb-20">
                    <div className="glass p-12 rounded-[4rem] shadow-2xl relative overflow-hidden">
                        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/5 rounded-full blur-[100px] -mr-32 -mt-32"></div>
                        <h3 className="text-2xl font-black text-emerald-950 dark:text-white mb-12 flex items-center uppercase tracking-tight">
                            <PencilIcon className="w-8 h-8 mr-4 text-emerald-600" />
                            Neural Configuration
                        </h3>
                        <form className="space-y-12" onSubmit={(e) => { e.preventDefault(); handleSave(); }}>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                                <div className="space-y-8">
                                    <div className="space-y-2">
                                        <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Identity Display</label>
                                        <input 
                                            type="text" 
                                            name="displayName" 
                                            value={formData.displayName} 
                                            onChange={handleInputChange} 
                                            className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-bold outline-none"
                                            placeholder="Preferred Name"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Endpoint Secure</label>
                                        <input 
                                            type="email" 
                                            name="contactEmail" 
                                            value={formData.contactEmail} 
                                            onChange={handleInputChange} 
                                            className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-bold outline-none"
                                            placeholder="Contact Email"
                                        />
                                    </div>
                                </div>
                                <div className="space-y-2">
                                    <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Neural Descriptor (Bio)</label>
                                    <textarea 
                                        name="bio" 
                                        rows={5} 
                                        value={formData.bio} 
                                        onChange={handleInputChange} 
                                        className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-medium outline-none resize-none h-[calc(100%-1.5rem)]"
                                        placeholder="Synthesize your professional background..."
                                    ></textarea>
                                </div>
                            </div>

                            <div className="space-y-8">
                                <h4 className="text-[10px] font-black text-emerald-500 uppercase tracking-[0.4em] mb-4 opacity-50">Surface Parameters</h4>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                                    <div className="space-y-2">
                                        <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Hero Vector URL</label>
                                        <input 
                                            type="text" 
                                            name="coverPhoto" 
                                            value={formData.coverPhoto} 
                                            onChange={handleInputChange} 
                                            className="w-full glass-input rounded-2xl p-5 text-sm font-bold text-slate-900 dark:text-white outline-none" 
                                            placeholder="https://images.unsplash.com/photo-..." 
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Identity Core URL</label>
                                        <input 
                                            type="text" 
                                            name="profilePicture" 
                                            value={formData.profilePicture} 
                                            onChange={handleInputChange} 
                                            className="w-full glass-input rounded-2xl p-5 text-sm font-bold text-slate-900 dark:text-white outline-none" 
                                            placeholder="https://ui-avatars.com/api/..." 
                                        />
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-8 pt-6">
                                <h4 className="text-[10px] font-black text-emerald-500 uppercase tracking-[0.4em] mb-4 opacity-50">Interlink Connectors</h4>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                    {[
                                        { id: 'website', icon: '🌐', label: 'Web Matrix' },
                                        { id: 'linkedin', icon: 'in', label: 'Nexus Net' },
                                        { id: 'twitter', icon: 'tw', label: 'Signal Stream' },
                                        { id: 'github', icon: 'git', label: 'Code Repository' }
                                    ].map(link => (
                                        <div key={link.id} className="flex items-center glass p-2 rounded-2xl border border-white/20 shadow-inner group">
                                            <span className="w-12 h-12 flex items-center justify-center bg-white/50 dark:bg-white/5 rounded-xl font-black text-emerald-600 mr-4 shadow-sm transition-transform group-focus-within:rotate-12">{link.icon}</span>
                                            <input type="text" name={link.id} value={(formData.socialLinks as any)[link.id]} onChange={(e) => handleInputChange(e, 'socialLinks')} className="flex-1 bg-transparent border-none focus:ring-0 text-sm font-bold text-slate-900 dark:text-white placeholder-emerald-300" placeholder={link.label} />
                                        </div>
                                    ))}
                                </div>
                            </div>

                            <div className="flex justify-center pt-10 border-t border-white/10">
                                <button 
                                    type="submit" 
                                    disabled={isSaving}
                                    className="px-16 py-5 bg-emerald-600 text-white font-black uppercase tracking-[0.2em] rounded-[2.5rem] shadow-2xl shadow-emerald-500/30 hover:bg-emerald-700 transition-all transform hover:scale-105 active:scale-95 flex items-center text-sm border border-white/20 backdrop-blur-sm"
                                >
                                    {isSaving ? 'Synchronizing Neurons...' : 'Finalize Calibration'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
      </div>
    </div>
  );
};

export default UserProfileModal;