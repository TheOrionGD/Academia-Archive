import React, { useState, useMemo } from 'react';
import { Role, User, Course, Progress, ChatSession } from '../types';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { UserGroupIcon, AcademicCapIcon, ChartBarIcon, TrashIcon, PlusIcon, XCircleIcon, PencilIcon, ChatBubbleLeftRightIcon, SparklesIcon, EyeIcon } from './icons';
import { TRADITIONAL_USER_AVATAR } from '../constants';
import EditCourseModal from './EditCourseModal';
import ChatWindow from './ChatWindow';
import { generateSystemReport } from '../services/geminiService';
import UserProfileModal from './UserProfileModal';


interface AdminDashboardProps {
    user: User;
    users: User[];
    courses: Course[];
    progress: Progress[];
    chatSessions: ChatSession[];
    onDeleteUser: (userId: number) => void;
    onDeleteCourse: (courseId: number) => void;
    onEditCourse: (course: Course) => void;
    onChangeUserRole: (userId: number, newRole: Role) => void;
    onAddUser: (user: Omit<User, 'id' | 'enrolledCourseIds'>) => { success: boolean, message: string };
    onSendMessage: (courseId: number, studentId: number, content: string, senderId: number) => void;
    onUpdateUser?: (user: User) => void;
}

type AdminTab = 'analytics' | 'users' | 'courses' | 'messages';

const AdminDashboard: React.FC<AdminDashboardProps> = ({user, users, courses, progress, chatSessions, onDeleteUser, onDeleteCourse, onEditCourse, onChangeUserRole, onAddUser, onSendMessage, onUpdateUser}) => {
    const [activeTab, setActiveTab] = useState<AdminTab>('analytics');
    
    // Add User Modal State
    const [showAddUserModal, setShowAddUserModal] = useState(false);
    const [newUserName, setNewUserName] = useState('');
    const [newUserUsername, setNewUserUsername] = useState('');
    const [newUserPassword, setNewUserPassword] = useState('');
    const [newUserRole, setNewUserRole] = useState<Role>(Role.Instructor);
    const [addUserError, setAddUserError] = useState('');

    // Edit Course State
    const [editingCourse, setEditingCourse] = useState<Course | null>(null);

    // Chat State
    const [activeChatSessionId, setActiveChatSessionId] = useState<string | null>(null);

    // Report State
    const [systemReport, setSystemReport] = useState('');
    const [generatingReport, setGeneratingReport] = useState(false);

    // View User Profile State
    const [viewingUser, setViewingUser] = useState<User | null>(null);

    // Filter chats for Admin (Course ID 0)
    const adminChats = useMemo(() => {
        return chatSessions.filter(s => s.courseId === 0).sort((a, b) => new Date(b.lastMessageAt).getTime() - new Date(a.lastMessageAt).getTime());
    }, [chatSessions]);

    const activeSession = chatSessions.find(s => s.id === activeChatSessionId);

    const handleDeleteUserClick = (user: User) => {
        if(window.confirm(`Are you sure you want to delete the user "${user.name}"? This action cannot be undone.`)) {
            onDeleteUser(user.id);
        }
    }
    
    const handleDeleteCourseClick = (course: Course) => {
        if(window.confirm(`Are you sure you want to delete the course "${course.title}"? This action cannot be undone.`)) {
            onDeleteCourse(course.id);
        }
    }

    const handleSaveEditedCourse = (updatedCourse: Course) => {
        onEditCourse(updatedCourse);
        setEditingCourse(null);
    };

    const handleAddUserSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setAddUserError('');
        if (!newUserName || !newUserUsername || !newUserPassword) {
            setAddUserError('All fields are required.');
            return;
        }
        
        const result = onAddUser({
            name: `${newUserName} (${newUserRole})`,
            username: newUserUsername,
            password: newUserPassword,
            role: newUserRole
        });

        if (result.success) {
            setShowAddUserModal(false);
            setNewUserName('');
            setNewUserUsername('');
            setNewUserPassword('');
            setNewUserRole(Role.Instructor);
        } else {
            setAddUserError(result.message);
        }
    };

    const handleGenerateSystemReport = async () => {
        setGeneratingReport(true);
        try {
            const report = await generateSystemReport(users, courses, progress);
            setSystemReport(report);
        } catch (error) {
            alert('Failed to generate system report.');
        } finally {
            setGeneratingReport(false);
        }
    };

    const handleUpdateUserProfile = (updatedUser: User) => {
        if (onUpdateUser) {
            onUpdateUser(updatedUser);
            if (viewingUser && viewingUser.id === updatedUser.id) {
                setViewingUser(updatedUser);
            }
        }
    };

    const getInstructorNames = (instructorIds: number[]) => {
        return users
            .filter(u => instructorIds.includes(u.id))
            .map(u => u.name.replace(/ \(.+\)/, ''))
            .join(', ') || 'N/A';
    };

    const renderAnalytics = () => {
        const totalUsers = users.length;
        const totalCourses = courses.length;
        const engagedUserIds = new Set(progress.filter(p => p.completedLessons.length > 0).map(p => p.userId));
        const studentUsers = users.filter(u => u.role === Role.Student).length;
        const engagementRate = studentUsers > 0 ? (engagedUserIds.size / studentUsers) * 100 : 0;
        
        const coursePopularityData = courses
            .map(c => ({
                name: c.title.substring(0, 15) + (c.title.length > 15 ? '...' : ''),
                students: users.filter(u => u.enrolledCourseIds.includes(c.id)).length
            }))
            .sort((a, b) => b.students - a.students)
            .slice(0, 10);

        const styles = users
            .filter(u => u.role === Role.Student)
            .map(u => u.preferences?.learningStyle || 'Unspecified');
        const styleData = Object.entries(styles.reduce((acc, style) => {
            acc[style] = (acc[style] || 0) + 1;
            return acc;
        }, {} as Record<string, number>)).map(([name, value]) => ({ name, value }));
        
        const STYLE_COLORS = ['#059669', '#10b981', '#34d399', '#f43f5e', '#e11d48', '#be123c'];

        const roleDistributionData = [
            { name: 'Students', value: users.filter(u => u.role === Role.Student).length, color: '#059669' },
            { name: 'Instructors', value: users.filter(u => u.role === Role.Instructor).length, color: '#10b981' },
            { name: 'Admins', value: users.filter(u => u.role === Role.Admin).length, color: '#f43f5e' },
        ].filter(d => d.value > 0);

        let studentMessages = 0;
        let instructorMessages = 0;
        chatSessions.forEach(s => {
            s.messages.forEach(m => {
                if (m.role === Role.Student) studentMessages++;
                if (m.role === Role.Instructor) instructorMessages++;
            });
        });

        const totalLessonsCompleted = progress.reduce((acc, p) => acc + p.completedLessons.length, 0);
        const totalInstructorAssignments = courses.reduce((acc, c) => acc + c.instructorIds.length, 0);

        const interactionData = [
            {
                name: 'Students',
                Academic: totalLessonsCompleted,
                Communication: studentMessages
            },
            {
                name: 'Instructors',
                Academic: totalInstructorAssignments,
                Communication: instructorMessages
            }
        ];

        return (
            <div className="space-y-8 animate-fade-in pb-10">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                    <div className="bg-white/40 dark:bg-emerald-900/10 backdrop-blur-md p-6 rounded-2xl shadow-sm border border-emerald-100 dark:border-emerald-800 flex items-center space-x-4 transition-all">
                        <div className="bg-emerald-100 dark:bg-emerald-900/30 p-4 rounded-full"><UserGroupIcon className="w-8 h-8 text-emerald-600" /></div>
                        <div>
                            <p className="text-xs font-bold text-emerald-500/70 dark:text-emerald-400 uppercase tracking-wide">Total Users</p>
                            <p className="text-3xl font-extrabold text-emerald-950 dark:text-white">{totalUsers}</p>
                        </div>
                    </div>
                    <div className="bg-white/40 dark:bg-emerald-900/10 backdrop-blur-md p-6 rounded-2xl shadow-sm border border-emerald-100 dark:border-emerald-800 flex items-center space-x-4">
                        <div className="bg-emerald-100 dark:bg-emerald-900/30 p-4 rounded-full"><AcademicCapIcon className="w-8 h-8 text-emerald-600" /></div>
                        <div>
                            <p className="text-xs font-bold text-emerald-500/70 dark:text-emerald-400 uppercase tracking-wide">Total Courses</p>
                            <p className="text-3xl font-extrabold text-emerald-950 dark:text-white">{totalCourses}</p>
                        </div>
                    </div>
                    <div className="bg-white/40 dark:bg-emerald-900/10 backdrop-blur-md p-6 rounded-2xl shadow-sm border border-emerald-100 dark:border-emerald-800 flex items-center space-x-4">
                        <div className="bg-emerald-100 dark:bg-emerald-900/30 p-4 rounded-full"><ChartBarIcon className="w-8 h-8 text-emerald-600" /></div>
                        <div>
                            <p className="text-xs font-bold text-emerald-500/70 dark:text-emerald-400 uppercase tracking-wide">Engagement</p>
                            <p className="text-3xl font-extrabold text-emerald-950 dark:text-white">{engagementRate.toFixed(0)}%</p>
                        </div>
                    </div>
                    <div className="bg-white/40 dark:bg-rose-900/10 backdrop-blur-md p-6 rounded-2xl shadow-sm border border-rose-100 dark:border-rose-900/20 flex items-center space-x-4">
                        <div className="bg-rose-100 dark:bg-rose-900/30 p-4 rounded-full"><ChatBubbleLeftRightIcon className="w-8 h-8 text-rose-600" /></div>
                        <div>
                            <p className="text-xs font-bold text-rose-500/70 dark:text-rose-400 uppercase tracking-wide">Support Msg</p>
                            <p className="text-3xl font-extrabold text-rose-950 dark:text-white">{adminChats.length}</p>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    <div className="glass p-6 rounded-[2rem] min-h-[350px]">
                        <h3 className="text-lg font-bold text-emerald-950 dark:text-white mb-6">Top Courses by Enrollment</h3>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%" aspect={2}>
                                <BarChart data={coursePopularityData} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                                    <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} opacity={0.1} />
                                    <XAxis type="number" hide />
                                    <YAxis dataKey="name" type="category" width={100} tick={{fill: '#059669', fontSize: 10}} />
                                    <Tooltip contentStyle={{ backgroundColor: '#064e3b', borderColor: '#065f46', color: '#ecfdf5', borderRadius: '8px' }} />
                                    <Bar dataKey="students" fill="#059669" radius={[0, 4, 4, 0]} barSize={20} />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    <div className="glass p-6 rounded-[2rem] min-h-[350px]">
                        <h3 className="text-lg font-bold text-emerald-950 dark:text-white mb-6">Student Learning Styles</h3>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%" aspect={2}>
                                <PieChart>
                                    <Pie data={styleData} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                                        {styleData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={STYLE_COLORS[index % STYLE_COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip contentStyle={{ backgroundColor: '#064e3b', borderRadius: '8px', border: 'none', color: '#fff' }} />
                                    <Legend verticalAlign="bottom" height={36} iconType="circle" />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    <div className="glass p-6 rounded-[2rem] min-h-[350px]">
                        <h3 className="text-lg font-bold text-emerald-950 dark:text-white mb-6">System User Distribution</h3>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%" aspect={2}>
                                <PieChart>
                                    <Pie data={roleDistributionData} cx="50%" cy="50%" outerRadius={80} dataKey="value" labelLine={false}>
                                        {roleDistributionData.map((entry, index) => (
                                            <Cell key={`cell-role-${index}`} fill={entry.color} />
                                        ))}
                                    </Pie>
                                    <Tooltip contentStyle={{ backgroundColor: '#064e3b', borderRadius: '8px', border: 'none', color: '#fff' }} />
                                    <Legend verticalAlign="bottom" height={36} iconType="circle" />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    <div className="glass p-6 rounded-[2rem] min-h-[350px]">
                        <h3 className="text-lg font-bold text-emerald-950 dark:text-white mb-6">Role-Based Activity Levels</h3>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%" aspect={2}>
                                <BarChart data={interactionData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                                    <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                                    <XAxis dataKey="name" tick={{fill: '#059669', fontSize: 12}} />
                                    <YAxis tick={{fill: '#059669', fontSize: 12}} />
                                    <Tooltip contentStyle={{ backgroundColor: '#064e3b', borderColor: '#065f46', color: '#ecfdf5', borderRadius: '8px' }} />
                                    <Legend />
                                    <Bar dataKey="Academic" fill="#059669" radius={[4, 4, 0, 0]} />
                                    <Bar dataKey="Communication" fill="#f43f5e" radius={[4, 4, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                <div className="bg-gradient-to-br from-emerald-900 to-emerald-950 rounded-[2.5rem] p-8 text-white shadow-lg border border-emerald-800 relative overflow-hidden">
                     <div className="absolute top-0 right-0 w-64 h-64 bg-rose-500 rounded-full filter blur-[100px] opacity-20"></div>
                     <div className="relative z-10">
                        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                            <div>
                                <h3 className="text-2xl font-bold flex items-center">
                                    <SparklesIcon className="w-7 h-7 mr-3 text-rose-400" />
                                    AI System Intelligence Report
                                </h3>
                                <p className="text-emerald-300 text-sm mt-2 max-w-xl font-medium">
                                    Generate a comprehensive, AI-driven analysis of user activity, course performance trends, and instructor workload distribution.
                                </p>
                            </div>
                            <button 
                                onClick={handleGenerateSystemReport}
                                disabled={generatingReport}
                                className="px-8 py-4 bg-rose-600/90 hover:bg-rose-600 text-white rounded-2xl font-black uppercase tracking-widest text-xs transition-all disabled:opacity-50 flex items-center whitespace-nowrap backdrop-blur-sm border border-white/10 shadow-xl active:scale-95"
                            >
                                {generatingReport ? 'Analyzing Data...' : 'Generate AI Report'}
                            </button>
                        </div>
                        {systemReport && (
                            <div className="mt-8 bg-black/20 backdrop-blur-md p-8 rounded-[2rem] border border-white/10 max-h-[400px] overflow-y-auto custom-scrollbar shadow-inner">
                                <div className="prose prose-invert prose-sm max-w-none leading-relaxed text-emerald-50" dangerouslySetInnerHTML={{ __html: systemReport.replace(/\*\?(.*?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br/>') }}></div>
                            </div>
                        )}
                     </div>
                </div>
            </div>
        );
    };

    const renderUserManagement = () => (
        <div className="glass p-8 rounded-[3rem] animate-fade-in">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
                <h3 className="text-xl font-black text-emerald-950 dark:text-white uppercase tracking-tight">User Directory</h3>
                <button onClick={() => setShowAddUserModal(true)} className="flex items-center space-x-2 px-6 py-3 bg-emerald-600/90 hover:bg-emerald-600 text-white rounded-2xl hover:bg-emerald-700 text-xs font-black uppercase tracking-widest shadow-xl transition-all active:scale-95 border border-white/10 backdrop-blur-sm">
                    <PlusIcon className="w-4 h-4" />
                    <span>Add User</span>
                </button>
            </div>
            <div className="overflow-x-auto rounded-2xl border border-white/20">
                <table className="min-w-full divide-y divide-emerald-100/20 dark:divide-emerald-800/50">
                    <thead className="bg-emerald-50/50 dark:bg-emerald-800/30">
                        <tr>
                            <th className="px-6 py-4 text-left text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">User</th>
                            <th className="px-6 py-4 text-left text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Contact</th>
                            <th className="px-6 py-4 text-left text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Role</th>
                            <th className="px-6 py-4 text-right text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-emerald-50 dark:divide-emerald-900/50 bg-white/30 dark:bg-transparent">
                        {users.map(u => (
                            <tr key={u.id} className="hover:bg-white/50 dark:hover:bg-white/5 transition-colors">
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className="flex items-center">
                                        <img className="h-10 w-10 rounded-xl object-cover border border-emerald-100 shadow-sm" src={u.profilePicture || TRADITIONAL_USER_AVATAR} alt="" />
                                        <div className="ml-4">
                                            <div className="text-sm font-bold text-emerald-950 dark:text-white">{u.displayName || u.name}</div>
                                            <div className="text-xs text-emerald-500/70">@{u.username}</div>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-emerald-800 dark:text-emerald-300 font-medium">{u.contactEmail || 'N/A'}</td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm">
                                    <select value={u.role} onChange={(e) => onChangeUserRole(u.id, e.target.value as Role)} className="py-2 px-4 glass-input rounded-xl text-xs text-emerald-950 dark:text-white font-bold appearance-none cursor-pointer">
                                        {Object.values(Role).map(role => <option key={role} value={role}>{role}</option>)}
                                    </select>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-right text-sm space-x-2">
                                    <button onClick={() => setViewingUser(u)} className="text-emerald-600 hover:text-emerald-900 p-2 hover:bg-emerald-50 dark:hover:bg-white/5 rounded-xl transition-all"><EyeIcon className="w-5 h-5" /></button>
                                    <button onClick={() => handleDeleteUserClick(u)} className="text-rose-600 hover:text-rose-900 p-2 hover:bg-rose-50 dark:hover:bg-white/5 rounded-xl transition-all"><TrashIcon className="w-5 h-5" /></button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );

    const renderCourseManagement = () => (
        <div className="glass p-8 rounded-[3rem] animate-fade-in">
            <h3 className="text-xl font-black mb-8 text-emerald-950 dark:text-white uppercase tracking-tight">Course Catalog</h3>
             <div className="overflow-x-auto rounded-2xl border border-white/20">
                <table className="min-w-full divide-y divide-emerald-100/20 dark:divide-emerald-800/50">
                    <thead className="bg-emerald-50/50 dark:bg-emerald-800/30">
                        <tr>
                            <th className="px-6 py-4 text-left text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Course Title</th>
                            <th className="px-6 py-4 text-left text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Instructors</th>
                            <th className="px-6 py-4 text-right text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.2em]">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-emerald-50 dark:divide-emerald-900/50 bg-white/30 dark:bg-transparent">
                        {courses.map(course => (
                            <tr key={course.id} className="hover:bg-white/50 dark:hover:bg-white/5 transition-colors">
                                <td className="px-6 py-4 whitespace-nowrap text-sm font-bold text-emerald-950 dark:text-white">{course.title}</td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-emerald-600 dark:text-emerald-400 font-medium">{getInstructorNames(course.instructorIds)}</td>
                                <td className="px-6 py-4 whitespace-nowrap text-right text-sm space-x-2">
                                    <button onClick={() => setEditingCourse(course)} className="text-emerald-600 p-2 hover:bg-emerald-50 dark:hover:bg-white/5 rounded-xl transition-all"><PencilIcon className="w-5 h-5" /></button>
                                    <button onClick={() => handleDeleteCourseClick(course)} className="text-rose-600 p-2 hover:bg-rose-50 dark:hover:bg-white/5 rounded-xl transition-all"><TrashIcon className="w-5 h-5" /></button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );

    const renderMessages = () => (
        <div className="space-y-6 animate-fade-in">
            <h3 className="text-xl font-black text-emerald-950 dark:text-white uppercase tracking-tight">Support Inbox</h3>
            {adminChats.length > 0 ? (
                <div className="grid grid-cols-1 gap-4">
                    {adminChats.map(session => {
                        const instructor = users.find(u => u.id === session.studentId);
                        const lastMessage = session.messages[session.messages.length - 1];
                        return (
                             <div key={session.id} onClick={() => setActiveChatSessionId(session.id)} className="glass p-6 rounded-[2rem] shadow-sm cursor-pointer hover:shadow-xl hover:-translate-y-1 transition-all">
                                <div className="flex justify-between items-start">
                                  <div className="flex items-center space-x-4">
                                    <div className="bg-rose-100 dark:bg-rose-900/50 p-3 rounded-2xl shadow-inner"><ChatBubbleLeftRightIcon className="w-6 h-6 text-rose-600" /></div>
                                    <div><p className="font-black text-emerald-950 dark:text-white text-lg">{instructor?.displayName || instructor?.name}</p></div>
                                  </div>
                                  <span className="text-[10px] font-black text-emerald-500 bg-emerald-50 dark:bg-white/5 px-3 py-1 rounded-full uppercase tracking-widest">{new Date(session.lastMessageAt).toLocaleDateString()}</span>
                                </div>
                                <div className="mt-4 ml-16 p-4 glass rounded-2xl text-sm truncate shadow-inner">
                                    <span className="font-black text-emerald-900 dark:text-white">{lastMessage.senderName}:</span> <span className="text-emerald-800 dark:text-emerald-300 font-medium">{lastMessage.content}</span>
                                </div>
                              </div>
                        );
                    })}
                </div>
            ) : (
                <div className="text-center py-20 glass rounded-[3rem] border border-dashed border-emerald-200">
                    <ChatBubbleLeftRightIcon className="w-16 h-16 text-emerald-200 mx-auto mb-4" />
                    <p className="text-emerald-500 font-black uppercase tracking-widest text-xs">No support requests pending</p>
                </div>
            )}
        </div>
    );

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between mb-8">
          <div><h2 className="text-3xl font-black text-emerald-950 dark:text-white tracking-tight uppercase">Admin Control Center</h2></div>
      </div>
      
      <div className="border-b border-emerald-100/50 dark:border-emerald-800/50">
        <nav className="-mb-px flex space-x-10 overflow-x-auto" aria-label="Tabs">
            <button onClick={() => setActiveTab('analytics')} className={`py-5 px-1 border-b-2 font-black text-xs uppercase tracking-[0.2em] transition-all ${activeTab === 'analytics' ? 'border-emerald-600 text-emerald-600' : 'border-transparent text-emerald-500/70 hover:text-emerald-600'}`}>Analytics</button>
            <button onClick={() => setActiveTab('users')} className={`py-5 px-1 border-b-2 font-black text-xs uppercase tracking-[0.2em] transition-all ${activeTab === 'users' ? 'border-emerald-600 text-emerald-600' : 'border-transparent text-emerald-500/70 hover:text-emerald-600'}`}>Users</button>
            <button onClick={() => setActiveTab('courses')} className={`py-5 px-1 border-b-2 font-black text-xs uppercase tracking-[0.2em] transition-all ${activeTab === 'courses' ? 'border-emerald-600 text-emerald-600' : 'border-transparent text-emerald-500/70 hover:text-emerald-600'}`}>Courses</button>
            <button onClick={() => setActiveTab('messages')} className={`py-5 px-1 border-b-2 font-black text-xs uppercase tracking-[0.2em] transition-all ${activeTab === 'messages' ? 'border-rose-600 text-rose-600' : 'border-transparent text-emerald-500/70 hover:text-rose-600'}`}>Messages</button>
        </nav>
      </div>

      <div className="mt-10">
          {activeTab === 'analytics' && renderAnalytics()}
          {activeTab === 'users' && renderUserManagement()}
          {activeTab === 'courses' && renderCourseManagement()}
          {activeTab === 'messages' && renderMessages()}
      </div>

      {showAddUserModal && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4 backdrop-blur-md">
              <div className="glass rounded-[3rem] p-10 w-full max-w-md shadow-2xl animate-scale-in">
                  <h3 className="text-2xl font-black mb-8 text-emerald-950 dark:text-white uppercase tracking-tight">Add New User</h3>
                  <form onSubmit={handleAddUserSubmit} className="space-y-6">
                      <div className="space-y-1">
                          <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Full Name</label>
                          <input type="text" value={newUserName} onChange={(e) => setNewUserName(e.target.value)} placeholder="Full Name" className="w-full glass-input rounded-2xl p-4 text-emerald-950 dark:text-white font-bold" required />
                      </div>
                      <div className="space-y-1">
                          <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Username</label>
                          <input type="text" value={newUserUsername} onChange={(e) => setNewUserUsername(e.target.value)} placeholder="Username" className="w-full glass-input rounded-2xl p-4 text-emerald-950 dark:text-white font-bold" required />
                      </div>
                      <div className="space-y-1">
                          <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Password</label>
                          <input type="password" value={newUserPassword} onChange={(e) => setNewUserPassword(e.target.value)} placeholder="Password" className="w-full glass-input rounded-2xl p-4 text-emerald-950 dark:text-white font-bold" required />
                      </div>
                      <div className="space-y-1">
                          <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">Role Selection</label>
                          <select value={newUserRole} onChange={(e) => setNewUserRole(e.target.value as Role)} className="w-full glass-input rounded-2xl p-4 text-emerald-950 dark:text-white font-bold appearance-none cursor-pointer">
                              <option value={Role.Student}>Student</option>
                              <option value={Role.Instructor}>Instructor</option>
                              <option value={Role.Admin}>Admin</option>
                          </select>
                      </div>
                      <div className="flex justify-end space-x-4 pt-6">
                          <button type="button" onClick={() => setShowAddUserModal(false)} className="px-6 py-3 bg-white/50 dark:bg-emerald-800/30 rounded-xl text-emerald-700 dark:text-emerald-100 font-black uppercase tracking-widest text-[10px] transition-all hover:bg-white/80">Cancel</button>
                          <button type="submit" className="px-8 py-3 bg-emerald-600 text-white rounded-xl font-black uppercase tracking-widest text-[10px] hover:bg-emerald-700 shadow-xl shadow-emerald-500/20 active:scale-95 transition-all">Create User</button>
                      </div>
                  </form>
              </div>
          </div>
      )}

      {editingCourse && (
          <EditCourseModal course={editingCourse} onClose={() => setEditingCourse(null)} onSave={handleSaveEditedCourse} />
      )}

      {viewingUser && (
          <UserProfileModal user={viewingUser} allCourses={courses} userProgress={progress.filter(p => p.userId === viewingUser.id)} onClose={() => setViewingUser(null)} onUpdateUser={handleUpdateUserProfile} />
      )}

      {activeSession && activeChatSessionId && (
           <ChatWindow currentUser={user} session={activeSession} courseTitle="Administration Support" instructors={users.filter(u => u.id === activeSession.studentId)} onSendMessage={(content) => onSendMessage(0, activeSession.studentId, content, user.id)} onClose={() => setActiveChatSessionId(null)} />
      )}
    </div>
  );
};

export default AdminDashboard;