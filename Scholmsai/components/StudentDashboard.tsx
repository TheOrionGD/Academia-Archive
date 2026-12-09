import React, { useState, useMemo } from 'react';
import { User, Course, Progress, CourseRecommendation, LearningInsight, ChatSession, Role, UserPreferences } from '../types';
import { getCourseRecommendations, generateLearningInsights } from '../services/geminiService';
import CourseCard from './CourseCard';
import { SparklesIcon, SearchIcon, BookOpenIcon, ChatBubbleLeftRightIcon, CheckCircleIcon, ChartBarIcon, XCircleIcon, TrophyIcon, AdjustmentsIcon } from './icons';
import CourseDetail from './CourseDetail';
import ChatWindow from './ChatWindow';
import AIVoiceAssistant from './AIVoiceAssistant';
import { TRADITIONAL_USER_AVATAR } from '../constants';

interface StudentDashboardProps {
  user: User;
  allCourses: Course[];
  allProgress: Progress[];
  chatSessions: ChatSession[];
  allUsers: User[];
  onEnroll: (userId: number, courseId: number) => void;
  onToggleLesson: (userId: number, courseId: number, lessonId: number) => void;
  onToggleBookmark: (userId: number, courseId: number, lessonId: number) => void;
  onAskQuery: (studentId: number, courseId: number, lessonId: number, question: string, attachment?: string) => void;
  onUpdateQuizScore: (userId: number, courseId: number, lessonId: number, score: number) => void;
  onUpdateTimeSpent: (userId: number, courseId: number, lessonId: number, timeToAdd: number) => void;
  onAddReview: (courseId: number, review: { studentId: number; rating: number; comment: string }) => void;
  onSendMessage: (courseId: number, studentId: number, content: string, senderId: number) => void;
  onUpdatePreferences: (prefs: UserPreferences) => void;
  onNotifyInstructor: (studentId: number, courseId: number, prefs: UserPreferences) => void;
}

const StudentDashboard: React.FC<StudentDashboardProps> = ({ 
    user, allCourses, allProgress, chatSessions, allUsers, 
    onEnroll, onToggleLesson, onToggleBookmark, onAskQuery, onUpdateQuizScore, onUpdateTimeSpent, onAddReview, onSendMessage,
    onUpdatePreferences, onNotifyInstructor
}) => {
  const [recommendations, setRecommendations] = useState<CourseRecommendation[]>([]);
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);
  const [recommendationError, setRecommendationError] = useState<string | null>(null);

  const [selectedCourse, setSelectedCourse] = useState<Course | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState<'courses' | 'chats' | 'insights' | 'leaderboard'>('courses');
  const [activeChatCourseId, setActiveChatCourseId] = useState<number | null>(null);
  const [leaderboardSort, setLeaderboardSort] = useState<'totalScore' | 'lessonsCompleted' | 'avgScore'>('totalScore');

  const [insights, setInsights] = useState<LearningInsight | null>(null);
  const [loadingInsights, setLoadingInsights] = useState(false);
  const [insightsError, setInsightsError] = useState<string | null>(null);


  const { enrolledCourses, userProgress, availableCourses } = useMemo(() => {
    const enrolled = allCourses.filter(course => user.enrolledCourseIds.includes(course.id));
    const progress = allProgress.filter(p => p.userId === user.id);
    const available = allCourses.filter(course => !user.enrolledCourseIds.includes(course.id));
    return { enrolledCourses: enrolled, userProgress: progress, availableCourses: available };
  }, [user, allCourses, allProgress]);
  
  const filteredAvailableCourses = useMemo(() => {
    if (!searchTerm) return availableCourses;
    return availableCourses.filter(course => 
      course.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      course.description.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [searchTerm, availableCourses]);

  const leaderboardData = useMemo(() => {
      const students = allUsers.filter(u => u.role === Role.Student);
      return students.map(student => {
          const studentProgress = allProgress.filter(p => p.userId === student.id);
          const totalLessonsCompleted = studentProgress.reduce((acc, p) => acc + p.completedLessons.length, 0);
          
          let totalQuizScore = 0;
          let quizCount = 0;
          
          studentProgress.forEach(p => {
             const scores = Object.values(p.quizScores || {}) as number[];
             if (scores.length > 0) {
                 totalQuizScore += scores.reduce((a, b) => a + b, 0);
                 quizCount += scores.length;
             }
          });
          
          const avgScore = quizCount > 0 ? totalQuizScore / quizCount : 0;
          const totalScore = (totalLessonsCompleted * 10) + Math.round(avgScore);

          return {
              id: student.id,
              name: student.name,
              avatar: student.profilePicture || TRADITIONAL_USER_AVATAR,
              lessonsCompleted: totalLessonsCompleted,
              avgScore: Math.round(avgScore),
              totalScore
          };
      }).sort((a, b) => {
          const primary = (b[leaderboardSort] as number) - (a[leaderboardSort] as number);
          if (primary !== 0) return primary;
          return leaderboardSort !== 'totalScore' ? b.totalScore - a.totalScore : 0;
      }).slice(0, 10);
  }, [allUsers, allProgress, leaderboardSort]);

  const handleGetRecommendations = async () => {
    setLoadingRecommendations(true);
    setRecommendationError(null);
    try {
        const result = await getCourseRecommendations(user, allCourses, userProgress);
        setRecommendations(result);
    } catch (e) {
        setRecommendationError('AI recommendations unavailable, please try again later.');
    } finally {
        setLoadingRecommendations(false);
    }
  };

  const handleGetInsights = async () => {
      setLoadingInsights(true);
      setInsightsError(null);
      try {
        const result = await generateLearningInsights(user, allCourses, userProgress);
        setInsights(result);
      } catch (e) {
        setInsightsError('AI analysis unavailable, please try again later.');
      } finally {
        setLoadingInsights(false);
      }
  }
  
  const getProgressPercent = (courseId: number) => {
    const course = allCourses.find(c => c.id === courseId);
    const progress = userProgress.find(p => p.courseId === courseId);
    if (!course || !progress || course.lessons.length === 0) return 0;
    return (progress.completedLessons.length / course.lessons.length) * 100;
  };

  const handleOpenChat = (courseId: number) => {
      setActiveChatCourseId(courseId);
  }

  const handlePrintReport = () => {
      window.print();
  }
  
  if (selectedCourse) {
    return <CourseDetail 
              course={selectedCourse} 
              user={user} 
              allUsers={allUsers}
              onBack={() => setSelectedCourse(null)} 
              allProgress={allProgress}
              onToggleLesson={onToggleLesson}
              onToggleBookmark={onToggleBookmark}
              onUpdateQuizScore={onUpdateQuizScore}
              onUpdateTimeSpent={onUpdateTimeSpent}
              onAddReview={onAddReview}
              onSendMessage={onSendMessage}
              onOpenChat={() => setActiveChatCourseId(selectedCourse.id)}
              onUpdatePreferences={onUpdatePreferences}
              onNotifyInstructor={onNotifyInstructor}
            />;
  }

  const renderCoursesTab = () => (
     <div className="space-y-12 animate-fade-in">
      <section>
        <div className="flex items-center justify-between mb-8">
            <h3 className="text-2xl font-black text-emerald-900 dark:text-white tracking-tight">My Courses</h3>
            <span className="bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 px-4 py-1.5 rounded-2xl text-xs font-black uppercase tracking-wider">{enrolledCourses.length} active</span>
        </div>
        {enrolledCourses.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
            {enrolledCourses.map(course => {
                const progressVal = getProgressPercent(course.id);
                return (
                <CourseCard 
                    key={course.id} 
                    course={course} 
                    allUsers={allUsers}
                    onClick={() => setSelectedCourse(course)}
                    progress={progressVal}
                >
                    <div className="mt-2">
                        <div className="flex justify-between items-center mb-2">
                            <span className="text-[10px] font-black text-emerald-400 uppercase tracking-widest">Progress</span>
                            <span className={`text-xs font-black ${progressVal === 100 ? 'text-rose-600' : 'text-emerald-600'}`}>
                                {progressVal.toFixed(0)}%
                            </span>
                        </div>
                        <div className="w-full bg-emerald-100 dark:bg-emerald-800/50 rounded-full h-1.5 overflow-hidden">
                            <div
                                className={`h-full rounded-full transition-all duration-1000 ease-out ${progressVal === 100 ? 'bg-rose-500' : 'bg-emerald-600'}`}
                                style={{ width: `${progressVal}%` }}
                            ></div>
                        </div>
                        <button 
                            onClick={(e) => { e.stopPropagation(); handleOpenChat(course.id); }}
                            className="mt-6 w-full flex items-center justify-center space-x-2 px-4 py-2.5 bg-white/50 dark:bg-emerald-900/40 border border-emerald-200 dark:border-emerald-700 text-emerald-700 dark:text-emerald-300 rounded-2xl hover:bg-white dark:hover:bg-emerald-700 text-xs font-black uppercase tracking-widest transition-all shadow-sm backdrop-blur-sm"
                        >
                            <ChatBubbleLeftRightIcon className="w-4 h-4" />
                            <span>Messages</span>
                        </button>
                    </div>
                </CourseCard>
            )})}
            </div>
        ) : (
            <div className="p-12 text-center glass rounded-[2.5rem] border-2 border-dashed border-emerald-200 dark:border-emerald-700">
                <BookOpenIcon className="w-12 h-12 text-emerald-300 mx-auto mb-4" />
                <p className="text-emerald-500 dark:text-emerald-400 font-bold">You haven't enrolled in any courses yet.</p>
                <button onClick={() => setActiveTab('courses')} className="mt-4 text-emerald-600 font-black text-sm uppercase tracking-widest hover:underline">Explore Catalog</button>
            </div>
        )}
      </section>
      
      <section>
        <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
            <h3 className="text-2xl font-black text-emerald-900 dark:text-white tracking-tight">Explore Knowledge</h3>
            <div className="relative w-full md:w-80">
                <input
                    type="text"
                    placeholder="Search curriculum..."
                    value={searchTerm}
                    onChange={e => setSearchTerm(e.target.value)}
                    className="w-full pl-12 pr-4 py-2.5 glass-input rounded-2xl focus:ring-2 focus:ring-emerald-500/20 outline-none transition-all text-sm font-medium text-slate-950 dark:text-white"
                />
                <SearchIcon className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-emerald-400" />
            </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8">
            {filteredAvailableCourses.map(course => (
                <CourseCard 
                    key={course.id} 
                    course={course} 
                    allUsers={allUsers}
                    onClick={() => onEnroll(user.id, course.id)}
                >
                    <button 
                      onClick={(e) => { e.stopPropagation(); onEnroll(user.id, course.id); }}
                      className="mt-4 w-full px-6 py-3 bg-emerald-600/90 hover:bg-emerald-600 text-white text-xs font-black uppercase tracking-widest rounded-2xl transition-all shadow-lg shadow-emerald-600/20 active:scale-95 border border-white/10 backdrop-blur-sm"
                    >
                      Enroll Now
                    </button>
                </CourseCard>
            ))}
        </div>
      </section>

      <section className="bg-gradient-to-br from-emerald-900 to-emerald-950 p-10 rounded-[3rem] text-white shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500 rounded-full blur-[100px] opacity-20 -mr-20 -mt-20"></div>
        <div className="relative z-10">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between mb-8 gap-6">
                <div>
                    <h3 className="text-3xl font-black tracking-tight flex items-center gap-3">
                        <SparklesIcon className="w-8 h-8 text-rose-400" />
                        AI Personalization Hub
                    </h3>
                    <p className="text-emerald-200/80 mt-2 font-medium max-w-xl">Our Gemini-powered engine analyzes your learning style to recommend the perfect next step for your career path.</p>
                </div>
                <button
                    onClick={handleGetRecommendations}
                    disabled={loadingRecommendations}
                    className="flex items-center justify-center space-x-3 px-8 py-4 bg-white/90 hover:bg-white text-emerald-900 rounded-2xl font-black uppercase tracking-widest text-xs disabled:bg-emerald-400 transition-all shadow-xl active:scale-95 backdrop-blur-sm border border-white/20"
                >
                    <SparklesIcon className="w-4 h-4 text-rose-500" />
                    <span>{loadingRecommendations ? 'Thinking...' : 'Get New Matches'}</span>
                </button>
            </div>
            
            {recommendationError && (
                 <div className="p-4 bg-rose-500/20 border border-rose-500/30 rounded-2xl text-rose-200 flex items-center backdrop-blur-sm">
                     <XCircleIcon className="w-5 h-5 mr-3" />
                     {recommendationError}
                 </div>
            )}

            {loadingRecommendations && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {[...Array(3)].map((_, i) => (
                        <div key={i} className="bg-white/5 backdrop-blur-sm rounded-3xl p-6 animate-pulse border border-white/10">
                            <div className="h-32 bg-white/10 rounded-2xl mb-4"></div>
                            <div className="h-4 bg-white/20 rounded w-3/4 mb-2"></div>
                            <div className="h-4 bg-white/10 rounded w-full"></div>
                        </div>
                    ))}
                </div>
            )}
            
            {!loadingRecommendations && !recommendationError && recommendations.length > 0 && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {recommendations.map(rec => {
                        const course = allCourses.find(c => c.id === rec.courseId);
                        return course ? (
                        <div key={rec.courseId} className="bg-white/10 backdrop-blur-md p-6 rounded-[2rem] border border-white/10 hover:bg-white/15 transition-all group flex flex-col">
                            <h4 className="font-black text-xl text-white mb-2 line-clamp-1">{rec.courseName}</h4>
                            <p className="text-emerald-200 text-sm leading-relaxed mb-6 flex-grow">
                                <span className="text-rose-400 font-black mr-1 uppercase text-[10px]">Why?</span> {rec.reason}
                            </p>
                            <button 
                                onClick={() => onEnroll(user.id, course.id)}
                                className="w-full py-3 bg-white/10 hover:bg-emerald-500 text-white rounded-xl text-xs font-black uppercase tracking-widest border border-white/20 transition-all"
                            >
                                Enroll
                            </button>
                        </div>
                        ) : null;
                    })}
                </div>
            )}
        </div>
      </section>
    </div>
  );

  const renderInsightsTab = () => (
      <div className="space-y-8 animate-fade-in">
          <div className="bg-emerald-900 rounded-[3rem] p-10 text-white shadow-2xl relative overflow-hidden border border-white/5">
              <div className="absolute -top-10 -right-10 w-64 h-64 bg-emerald-600 rounded-full blur-[120px] opacity-30"></div>
              <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-8">
                  <div className="max-w-xl">
                      <h3 className="text-3xl font-black tracking-tight flex items-center mb-4">
                          <ChartBarIcon className="w-10 h-10 text-emerald-400 mr-4" />
                          Competency Report
                      </h3>
                      <p className="text-emerald-200/60 font-medium text-lg leading-relaxed">
                          Your learning trajectory is unique. Our AI synthesizes your performance data into an official academic analysis.
                      </p>
                  </div>
                  <div className="flex items-center gap-4">
                    {insights && (
                        <button
                            onClick={handlePrintReport}
                            className="px-6 py-4 bg-white/10 border border-white/10 text-white font-black uppercase tracking-widest text-xs rounded-2xl hover:bg-white/20 transition-all flex items-center backdrop-blur-sm shadow-xl"
                        >
                            Save PDF
                        </button>
                    )}
                    <button
                        onClick={handleGetInsights}
                        disabled={loadingInsights}
                        className="px-8 py-4 bg-emerald-600/90 hover:bg-emerald-600 text-white font-black uppercase tracking-widest text-xs rounded-2xl shadow-xl shadow-emerald-600/30 transition-all flex items-center justify-center min-w-[220px] backdrop-blur-sm border border-white/10 active:scale-95"
                    >
                        {loadingInsights ? (
                            <span className="flex items-center">
                                <svg className="animate-spin -ml-1 mr-3 h-4 w-4 text-white" viewBox="0 0 24 24">
                                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                </svg>
                                Analysing...
                            </span>
                        ) : (
                            'Generate AI Analysis'
                        )}
                    </button>
                  </div>
              </div>
          </div>
          
          {insightsError && (
              <div className="p-12 glass rounded-[3rem] text-center flex flex-col items-center">
                  <XCircleIcon className="w-16 h-16 text-rose-400 mb-4" />
                  <h4 className="text-xl font-black text-rose-900 dark:text-white">Analysis Interrupted</h4>
                  <p className="text-rose-500 dark:text-rose-400 mt-2">{insightsError}</p>
              </div>
          )}

          {insights && !insightsError && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8 animate-fade-in-up print:block print:space-y-12">
                  <div className="md:col-span-2 glass p-10 rounded-[3rem] shadow-sm flex flex-col">
                      <h4 className="text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-[0.3em] mb-4">Executive Summary</h4>
                      <p className="text-emerald-800 dark:text-emerald-200 text-2xl font-bold leading-snug">
                          {insights.overallProgressSummary}
                      </p>
                  </div>

                  <div className="glass p-10 rounded-[3rem] shadow-sm">
                      <div className="flex items-center mb-8">
                          <div className="bg-emerald-50/50 dark:bg-emerald-900/20 p-4 rounded-3xl mr-5 backdrop-blur-sm border border-emerald-100/20">
                              <CheckCircleIcon className="w-8 h-8 text-emerald-600" />
                          </div>
                          <h4 className="text-xl font-black text-emerald-900 dark:text-white">Key Strengths</h4>
                      </div>
                      <ul className="space-y-6">
                          {insights.strengths.map((strength, idx) => (
                              <li key={idx} className="flex items-start text-emerald-700 dark:text-emerald-300 font-medium leading-relaxed">
                                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 mt-2.5 mr-4 flex-shrink-0"></span>
                                  {strength}
                              </li>
                          ))}
                      </ul>
                  </div>

                  <div className="glass p-10 rounded-[3rem] shadow-sm">
                      <div className="flex items-center mb-8">
                          <div className="bg-rose-50/50 dark:bg-rose-900/20 p-4 rounded-3xl mr-5 backdrop-blur-sm border border-rose-100/20">
                              <ChartBarIcon className="w-8 h-8 text-rose-600" />
                          </div>
                          <h4 className="text-xl font-black text-emerald-900 dark:text-white">Development Areas</h4>
                      </div>
                       <ul className="space-y-6">
                          {insights.areasForImprovement.map((area, idx) => (
                              <li key={idx} className="flex items-start text-emerald-700 dark:text-emerald-300 font-medium leading-relaxed">
                                  <span className="h-1.5 w-1.5 rounded-full bg-rose-500 mt-2.5 mr-4 flex-shrink-0"></span>
                                  {area}
                              </li>
                          ))}
                      </ul>
                  </div>

                   <div className="md:col-span-2 bg-emerald-600/90 p-12 rounded-[4rem] shadow-2xl text-white relative overflow-hidden group backdrop-blur-sm border border-white/10">
                      <div className="absolute top-0 right-0 w-80 h-80 bg-white/10 rounded-full blur-[80px] -mr-40 -mt-40 group-hover:scale-125 transition-transform duration-1000"></div>
                      <h4 className="text-2xl font-black mb-8 flex items-center gap-3">
                          <SparklesIcon className="w-8 h-8 text-rose-400" />
                          Recommended Next Steps
                      </h4>
                       <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                          {insights.recommendedActions.map((action, idx) => (
                              <div key={idx} className="bg-white/10 backdrop-blur-md p-6 rounded-[2rem] border border-white/20 hover:bg-white/20 transition-all shadow-lg">
                                  <p className="font-bold text-lg leading-relaxed">{action}</p>
                              </div>
                          ))}
                       </div>
                  </div>
              </div>
          )}
      </div>
  );

  const renderChatsTab = () => (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <h3 className="text-2xl font-black text-emerald-900 dark:text-white tracking-tight">Mentorship Conversations</h3>
        <span className="bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 px-4 py-1.5 rounded-2xl text-xs font-black uppercase tracking-wider">
          {chatSessions.filter(s => s.studentId === user.id).length} Active
        </span>
      </div>

      <div className="space-y-4">
        {chatSessions.filter(s => s.studentId === user.id).length > 0 ? (
          chatSessions
            .filter(s => s.studentId === user.id)
            .sort((a, b) => new Date(b.lastMessageAt).getTime() - new Date(a.lastMessageAt).getTime())
            .map(session => {
              const course = allCourses.find(c => c.id === session.courseId);
              const lastMsg = session.messages[session.messages.length - 1];
              return (
                <div 
                  key={session.id} 
                  onClick={() => handleOpenChat(session.courseId)}
                  className="glass p-6 rounded-[2rem] shadow-sm cursor-pointer hover:shadow-xl hover:-translate-y-1 transition-all group"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex items-center space-x-4">
                      <div className="bg-emerald-50 dark:bg-emerald-900/30 p-3 rounded-2xl group-hover:bg-emerald-100 transition-colors shadow-inner">
                        <ChatBubbleLeftRightIcon className="w-6 h-6 text-emerald-600" />
                      </div>
                      <div>
                        <h4 className="font-black text-emerald-900 dark:text-white text-lg">{course?.title || 'System Support'}</h4>
                        <p className="text-xs font-bold text-emerald-500 uppercase tracking-widest mt-1">Course Channel</p>
                      </div>
                    </div>
                    <span className="text-[10px] font-black text-gray-400 uppercase tracking-widest bg-gray-50/50 dark:bg-emerald-900/20 px-3 py-1 rounded-full border border-emerald-100/10">
                      {new Date(session.lastMessageAt).toLocaleDateString()}
                    </span>
                  </div>
                  <div className="bg-emerald-50/30 dark:bg-emerald-950/20 p-4 rounded-2xl border border-emerald-100/50 dark:border-emerald-800/30 shadow-inner">
                    <p className="text-sm text-emerald-800/70 dark:text-emerald-400/70 truncate">
                      <span className="font-black text-emerald-900 dark:text-emerald-200">{lastMsg.senderId === user.id ? 'You' : lastMsg.senderName}:</span> {lastMsg.content}
                    </p>
                  </div>
                </div>
              );
            })
        ) : (
          <div className="p-12 text-center glass rounded-[2.5rem] border-2 border-dashed border-emerald-200">
            <ChatBubbleLeftRightIcon className="w-12 h-12 text-emerald-300 mx-auto mb-4" />
            <p className="text-emerald-500 dark:text-emerald-400 font-bold">No mentorship conversations yet.</p>
            <p className="text-xs text-emerald-400 mt-2">Open a course to start chatting with instructors.</p>
          </div>
        )}
      </div>
    </div>
  );

  const renderLeaderboardTab = () => (
    <div className="space-y-8 animate-fade-in">
      <div className="bg-emerald-900 rounded-[3rem] p-10 text-white shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500 rounded-full blur-[100px] opacity-20 -mr-20 -mt-20"></div>
        <div className="relative z-10 flex flex-col md:flex-row items-center justify-between gap-6">
          <div>
            <h3 className="text-3xl font-black tracking-tight flex items-center gap-3">
              <TrophyIcon className="w-10 h-10 text-yellow-400" />
              Academic Hall of Fame
            </h3>
            <p className="text-emerald-200/80 mt-2 font-medium max-w-lg">Recognizing our top achievers based on consistency, quality, and curriculum mastery.</p>
          </div>
          <div className="flex glass p-1.5 rounded-2xl border border-white/10">
            {(['totalScore', 'lessonsCompleted', 'avgScore'] as const).map((sort) => (
              <button
                key={sort}
                onClick={() => setLeaderboardSort(sort)}
                className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${
                  leaderboardSort === sort ? 'bg-white text-emerald-900 shadow-lg' : 'text-white/60 hover:text-white'
                }`}
              >
                {sort.replace(/([A-Z])/g, ' $1')}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="glass rounded-[3rem] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="border-b border-emerald-50/10 dark:border-emerald-800/30">
                <th className="px-8 py-6 text-[10px] font-black text-emerald-400 uppercase tracking-[0.3em]">Rank</th>
                <th className="px-8 py-6 text-[10px] font-black text-emerald-400 uppercase tracking-[0.3em]">Scholar</th>
                <th className="px-8 py-6 text-[10px] font-black text-emerald-400 uppercase tracking-[0.3em] text-center">Modules</th>
                <th className="px-8 py-6 text-[10px] font-black text-emerald-400 uppercase tracking-[0.3em] text-center">Avg Score</th>
                <th className="px-8 py-6 text-[10px] font-black text-emerald-400 uppercase tracking-[0.3em] text-right">Total Pts</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-emerald-50/10 dark:divide-emerald-800/30">
              {leaderboardData.map((student, index) => (
                <tr 
                  key={student.id} 
                  className={`group transition-colors ${student.id === user.id ? 'bg-emerald-500/10' : 'hover:bg-white/5'}`}
                >
                  <td className="px-8 py-6">
                    <div className="flex items-center">
                       {index === 0 ? <TrophyIcon className="w-6 h-6 text-yellow-400" /> : 
                        index === 1 ? <TrophyIcon className="w-5 h-5 text-gray-400" /> :
                        index === 2 ? <TrophyIcon className="w-5 h-5 text-amber-600" /> :
                        <span className="text-lg font-black text-emerald-200 dark:text-emerald-800">#{index + 1}</span>}
                    </div>
                  </td>
                  <td className="px-8 py-6">
                    <div className="flex items-center space-x-4">
                      <img src={student.avatar} alt={student.name} className="w-10 h-10 rounded-xl object-cover border-2 border-white/20 shadow-sm" />
                      <div>
                        <p className="font-bold text-emerald-900 dark:text-white">{student.name.split(' (')[0]}</p>
                        {student.id === user.id && <span className="text-[8px] font-black text-emerald-500 uppercase tracking-widest">It's You</span>}
                      </div>
                    </div>
                  </td>
                  <td className="px-8 py-6 text-center">
                    <span className="font-black text-emerald-700 dark:text-emerald-300 bg-emerald-50/50 dark:bg-emerald-900/30 px-3 py-1 rounded-lg text-sm border border-white/10">{student.lessonsCompleted}</span>
                  </td>
                  <td className="px-8 py-6 text-center">
                    <span className="font-black text-emerald-700 dark:text-emerald-300 text-sm">{student.avgScore}%</span>
                  </td>
                  <td className="px-8 py-6 text-right">
                    <span className="font-black text-emerald-900 dark:text-emerald-100 text-lg">{student.totalScore}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const SidebarItem = ({ id, label, icon: Icon }: { id: typeof activeTab, label: string, icon: React.ElementType }) => (
      <button
          onClick={() => setActiveTab(id)}
          className={`w-full flex items-center space-x-4 px-6 py-4 rounded-2xl transition-all duration-300 ${
              activeTab === id 
              ? 'bg-emerald-600/90 text-white shadow-xl shadow-emerald-600/30 font-black border border-white/10 backdrop-blur-sm' 
              : 'text-emerald-700/60 dark:text-emerald-500 hover:bg-white/50 dark:hover:bg-white/5 hover:text-emerald-600 dark:hover:text-emerald-400 hover:shadow-md font-bold'
          }`}
      >
          <Icon className={`w-5 h-5 ${activeTab === id ? 'text-white' : 'text-emerald-400'}`} />
          <span className="text-xs uppercase tracking-widest">{label}</span>
      </button>
  );

  return (
    <div className="flex flex-col md:flex-row gap-10 min-h-[calc(100vh-10rem)]">
      <aside className="w-full md:w-72 flex-shrink-0">
        <div className="sticky top-28 space-y-2">
            <div className="mb-8 px-6">
                <h2 className="text-[10px] font-black text-emerald-400 uppercase tracking-[0.4em]">Navigator</h2>
            </div>
            <nav className="space-y-3">
                <SidebarItem id="courses" label="Curriculum" icon={BookOpenIcon} />
                <SidebarItem id="insights" label="Competency" icon={ChartBarIcon} />
                <SidebarItem id="leaderboard" label="Hall of Fame" icon={TrophyIcon} />
                <SidebarItem id="chats" label="Mentorship" icon={ChatBubbleLeftRightIcon} />
            </nav>
            
            <div className="mt-12 px-6">
                <div className="glass rounded-3xl p-6 border border-emerald-100/50 dark:border-emerald-800/30 shadow-inner">
                    <h4 className="text-[10px] font-black text-emerald-700 dark:text-emerald-400 uppercase tracking-widest mb-2">Academic Pulse</h4>
                    <p className="text-xs text-emerald-900/70 dark:text-emerald-200/50 font-bold leading-relaxed">
                        Currently enrolled in <span className="text-emerald-600 dark:text-emerald-400">{enrolledCourses.length}</span> specialized modules.
                    </p>
                </div>
            </div>
        </div>
      </aside>

      <main className="flex-1 bg-white/30 dark:bg-emerald-900/10 rounded-[3rem] p-4 md:p-2 transition-all">
          {activeTab === 'courses' && renderCoursesTab()}
          {activeTab === 'insights' && renderInsightsTab()}
          {activeTab === 'chats' && renderChatsTab()}
          {activeTab === 'leaderboard' && renderLeaderboardTab()}
      </main>

      <AIVoiceAssistant user={user} />

      {activeChatCourseId && (
          <ChatWindow
            currentUser={user}
            session={chatSessions.find(s => s.courseId === activeChatCourseId && s.studentId === user.id)}
            courseTitle={allCourses.find(c => c.id === activeChatCourseId)?.title || ''}
            instructors={allUsers.filter(u => allCourses.find(c => c.id === activeChatCourseId)?.instructorIds.includes(u.id))}
            onSendMessage={(content) => onSendMessage(activeChatCourseId, user.id, content, user.id)}
            onClose={() => setActiveChatCourseId(null)}
          />
      )}

    </div>
  );
};

export default StudentDashboard;