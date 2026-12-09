import React, { useState, useEffect, useRef } from 'react';
import { Course, Lesson, User, QuizQuestion, Progress, QuizFeedback, UserPreferences } from '../types';
import { summarizeLesson, generateQuizForLesson, getQuizFeedback, generateAdaptiveLessonContent, generateSpeech } from '../services/geminiService';
import { BackIcon, SparklesIcon, QuestionMarkCircleIcon, CheckCircleIcon, XCircleIcon, ChatBubbleLeftRightIcon, ClockIcon, StarIcon, AwardIcon, BookmarkIcon, SpeakerWaveIcon } from './icons';
import CertificateModal from './CertificateModal';
import LearningPreferencesModal from './LearningPreferencesModal';
import AskInstructorModal from './AskInstructorModal';

interface CourseDetailProps {
  course: Course;
  user: User;
  allUsers: User[];
  onBack: () => void;
  allProgress: Progress[];
  onToggleLesson: (userId: number, courseId: number, lessonId: number) => void;
  onToggleBookmark: (userId: number, courseId: number, lessonId: number) => void;
  onUpdateQuizScore: (userId: number, courseId: number, lessonId: number, score: number) => void;
  onUpdateTimeSpent: (userId: number, courseId: number, lessonId: number, timeToAdd: number) => void;
  onAddReview: (courseId: number, review: { studentId: number; rating: number; comment: string }) => void;
  onSendMessage: (courseId: number, studentId: number, content: string, senderId: number) => void;
  onOpenChat: () => void; 
  onUpdatePreferences: (prefs: UserPreferences) => void;
  onNotifyInstructor: (studentId: number, courseId: number, prefs: UserPreferences) => void;
}

// Audio Helper Functions
function decodeBase64(base64: string) {
    const binaryString = atob(base64);
    const len = binaryString.length;
    const bytes = new Uint8Array(len);
    for (let i = 0; i < len; i++) {
      bytes[i] = binaryString.charCodeAt(i);
    }
    return bytes;
  }

export const playPCM = async (base64: string, audioContext: AudioContext, speed: number = 1) => {
    const bytes = decodeBase64(base64);
    // Gemini TTS uses 24kHz, Mono, Int16 PCM
    const int16Data = new Int16Array(bytes.buffer);
    const sampleRate = 24000;
    const channels = 1;
    
    const buffer = audioContext.createBuffer(channels, int16Data.length, sampleRate);
    const channelData = buffer.getChannelData(0);
    for (let i = 0; i < int16Data.length; i++) {
        // Convert Int16 to Float32
        channelData[i] = int16Data[i] / 32768.0;
    }
    
    const source = audioContext.createBufferSource();
    source.buffer = buffer;
    source.playbackRate.value = speed;
    source.connect(audioContext.destination);
    source.start();
    return source;
}

const CourseDetail: React.FC<CourseDetailProps> = ({ 
    course, user, allUsers, onBack, allProgress, 
    onToggleLesson, onToggleBookmark, onUpdateQuizScore, onUpdateTimeSpent, onAddReview, onSendMessage, onOpenChat,
    onUpdatePreferences, onNotifyInstructor
}) => {
  const [summary, setSummary] = useState('');
  const [loadingSummary, setLoadingSummary] = useState(false);
  const [summarizedLessonId, setSummarizedLessonId] = useState<number | null>(null);
  const [summaryError, setSummaryError] = useState<string | null>(null);

  const [quiz, setQuiz] = useState<QuizQuestion[] | null>(null);
  const [loadingQuiz, setLoadingQuiz] = useState(false);
  const [quizForLessonId, setQuizForLessonId] = useState<number | null>(null);
  const [quizError, setQuizError] = useState<string | null>(null);

  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, string>>({});
  const [submittedQuiz, setSubmittedQuiz] = useState(false);
  const [quizFeedback, setQuizFeedback] = useState<QuizFeedback[] | null>(null);
  const [loadingFeedback, setLoadingFeedback] = useState(false);
  const [feedbackError, setFeedbackError] = useState<string | null>(null);
  
  const [expandedLessonId, setExpandedLessonId] = useState<number | null>(null);
  const startTimeRef = useRef<number | null>(null);

  // Adaptive Learning State
  const [isAdaptiveMode, setIsAdaptiveMode] = useState(false);
  const [adaptiveContentCache, setAdaptiveContentCache] = useState<Record<number, string>>({});
  const [loadingAdaptive, setLoadingAdaptive] = useState(false);
  const [adaptiveError, setAdaptiveError] = useState<string | null>(null);
  const [showPrefModal, setShowPrefModal] = useState(false);
  
  // Ask Question State
  const [askQuestionLesson, setAskQuestionLesson] = useState<Lesson | null>(null);
  
  // Audio/TTS State
  const [isPlayingAudio, setIsPlayingAudio] = useState(false);
  const [playingLessonId, setPlayingLessonId] = useState<number | null>(null);
  const [loadingAudio, setLoadingAudio] = useState(false);

  // Helper to map tone to voice
  const getVoiceFromPreference = (tone?: string) => {
    switch (tone) {
      case 'Friendly': return 'Kore';
      case 'Formal': return 'Charon';
      case 'Concise': return 'Puck';
      case 'Detailed': return 'Fenrir';
      case 'Motivational': return 'Zephyr';
      default: return 'Kore';
    }
  };

  // Helper to map pace to speed
  const getSpeedFromPreference = (pace?: string) => {
    switch (pace) {
      case 'Slow': return 0.75;
      case 'Fast': return 1.5;
      default: return 1.0;
    }
  };

  const [selectedVoice, setSelectedVoice] = useState(getVoiceFromPreference(user.preferences?.tonePreference));
  const [playbackSpeed, setPlaybackSpeed] = useState(getSpeedFromPreference(user.preferences?.pacePreference));
  
  const audioContextRef = useRef<AudioContext | null>(null);
  const audioSourceRef = useRef<AudioBufferSourceNode | null>(null);


  // Rating State
  const [userRating, setUserRating] = useState(5);
  const [userReview, setUserReview] = useState('');
  const [reviewSubmitted, setReviewSubmitted] = useState(false);

  // Certificate State
  const [showCertificate, setShowCertificate] = useState(false);

  const progress = allProgress.find(p => p.userId === user.id && p.courseId === course.id);
  const completedLessonIds = new Set(progress?.completedLessons || []);
  const bookmarkedLessonIds = new Set(progress?.bookmarkedLessonIds || []);
  const isCourseCompleted = course.lessons.length > 0 && completedLessonIds.size === course.lessons.length;
  
  // Effect to track time when a lesson is expanded
  useEffect(() => {
      if (expandedLessonId !== null) {
          // Start timer when lesson expands
          startTimeRef.current = Date.now();
          
          // Trigger Adaptive Load if mode is on and not cached
          if (isAdaptiveMode && !adaptiveContentCache[expandedLessonId]) {
              loadAdaptiveContent(expandedLessonId);
          }
      }
      return () => {
          // Stop timer when lesson collapses or component unmounts
          if (startTimeRef.current && expandedLessonId !== null) {
              const endTime = Date.now();
              // Calculate duration in seconds
              const durationSeconds = Math.floor((endTime - startTimeRef.current) / 1000);
              // Only update if significant time passed (> 1 second)
              if (durationSeconds > 0) {
                  onUpdateTimeSpent(user.id, course.id, expandedLessonId, durationSeconds);
              }
          }
          startTimeRef.current = null;
      };
  }, [expandedLessonId, user.id, course.id, onUpdateTimeSpent, isAdaptiveMode]);
  
  // Stop audio on unmount
  useEffect(() => {
      return () => stopAudio();
  }, []);

  // Update playback speed dynamically if audio is playing
  useEffect(() => {
      if (audioSourceRef.current) {
          audioSourceRef.current.playbackRate.value = playbackSpeed;
      }
  }, [playbackSpeed]);

  // Sync audio settings with user preferences if they change
  useEffect(() => {
      setSelectedVoice(getVoiceFromPreference(user.preferences?.tonePreference));
      setPlaybackSpeed(getSpeedFromPreference(user.preferences?.pacePreference));
  }, [user.preferences]);

  const loadAdaptiveContent = async (lessonId: number, prefsToUse?: UserPreferences) => {
      const lesson = course.lessons.find(l => l.id === lessonId);
      if (!lesson) return;

      const effectivePreferences = prefsToUse || user.preferences || {
          learningLevel: 'Intermediate',
          learningStyle: 'Scenario-based',
          tonePreference: 'Friendly',
          pacePreference: 'Normal'
      };

      setLoadingAdaptive(true);
      setAdaptiveError(null);
      try {
          const content = await generateAdaptiveLessonContent(effectivePreferences, lesson.title, lesson.content);
          setAdaptiveContentCache(prev => ({ ...prev, [lessonId]: content }));
      } catch (error) {
          setAdaptiveError("Could not generate adaptive content. Showing original.");
          // Fallback to original content in cache so UI isn't blank
          setAdaptiveContentCache(prev => ({ ...prev, [lessonId]: lesson.content }));
      } finally {
          setLoadingAdaptive(false);
      }
  };

  const handleAdaptiveToggle = () => {
    if (!isAdaptiveMode) {
        setShowPrefModal(true);
    } else {
        setIsAdaptiveMode(false);
    }
  };

  const handleSavePreferences = (prefs: UserPreferences) => {
      onUpdatePreferences(prefs);
      onNotifyInstructor(user.id, course.id, prefs);
      setIsAdaptiveMode(true);
      setShowPrefModal(false);
      setAdaptiveContentCache({});
      if (expandedLessonId) {
          loadAdaptiveContent(expandedLessonId, prefs);
      }
  };

  const handleToggleExpand = (lessonId: number) => {
      setExpandedLessonId(prev => prev === lessonId ? null : lessonId);
  };

  const handleSummarize = async (lesson: Lesson) => {
    setQuiz(null); setQuizForLessonId(null); setQuizFeedback(null);
    setSummaryError(null);
    if (summarizedLessonId === lesson.id && summary) {
        setSummary(''); setSummarizedLessonId(null); return;
    }
    setLoadingSummary(true); setSummarizedLessonId(lesson.id);
    try {
        const result = await summarizeLesson(lesson.title, lesson.content);
        setSummary(result);
    } catch (e) {
        setSummaryError('AI summary unavailable at this time.');
    } finally {
        setLoadingSummary(false);
    }
  };

  const handleGenerateQuiz = async (lesson: Lesson) => {
    setSummary(''); setSummarizedLessonId(null); setQuizFeedback(null);
    setQuizError(null);
    if (quizForLessonId === lesson.id && quiz) {
        setQuiz(null); setQuizForLessonId(null); return;
    }
    setLoadingQuiz(true); setQuizForLessonId(lesson.id);
    setSelectedAnswers({}); setSubmittedQuiz(false);
    try {
        const result = await generateQuizForLesson(lesson, user.preferences);
        setQuiz(result);
    } catch (e) {
        setQuizError('AI quiz generation unavailable at this time.');
    } finally {
        setLoadingQuiz(false);
    }
  };
  
  const stopAudio = () => {
      if (audioSourceRef.current) {
          audioSourceRef.current.stop();
          audioSourceRef.current = null;
      }
      setIsPlayingAudio(false);
      setPlayingLessonId(null);
  };
  
  const handleImmersiveReader = async (lesson: Lesson) => {
      if (isPlayingAudio && playingLessonId === lesson.id) {
          stopAudio();
          return;
      }
      if (isPlayingAudio) {
          stopAudio();
      }

      setLoadingAudio(true);
      setPlayingLessonId(lesson.id);
      
      let textToRead = lesson.content;
      if (isAdaptiveMode && adaptiveContentCache[lesson.id]) {
          const adaptiveText = adaptiveContentCache[lesson.id].replace(/<[^>]*>?/gm, '');
          textToRead = adaptiveText;
      }
      textToRead = textToRead.replace(/[*#_]/g, '').trim();

      try {
          const base64Audio = await generateSpeech(textToRead, selectedVoice);
          if (!audioContextRef.current) {
              audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
          }
          const source = await playPCM(base64Audio, audioContextRef.current, playbackSpeed);
          audioSourceRef.current = source;
          setIsPlayingAudio(true);
          source.onended = () => {
              setIsPlayingAudio(false);
              setPlayingLessonId(null);
              audioSourceRef.current = null;
          };
      } catch (error) {
          alert("Failed to generate speech. Please try again.");
          setPlayingLessonId(null);
      } finally {
          setLoadingAudio(false);
      }
  };
  
  const handleAnswerChange = (questionIndex: number, answer: string) => {
    setSelectedAnswers(prev => ({ ...prev, [questionIndex]: answer }));
  };

  const handleSubmitQuiz = async () => {
    if (!quiz || !quizForLessonId) return;
    
    let score = 0;
    quiz.forEach((q, idx) => {
        if (selectedAnswers[idx] === q.correctAnswer) score++;
    });
    const percentage = Math.round((score / quiz.length) * 100);
    onUpdateQuizScore(user.id, course.id, quizForLessonId, percentage);

    setSubmittedQuiz(true);
    setLoadingFeedback(true);
    setFeedbackError(null);
    try {
        const feedbackResult = await getQuizFeedback(quiz, selectedAnswers, user.preferences);
        setQuizFeedback(feedbackResult);
    } catch (e) {
        setFeedbackError('Could not retrieve AI feedback.');
    } finally {
        setLoadingFeedback(false);
    }
  }
  
  const handleSubmitReview = (e: React.FormEvent) => {
      e.preventDefault();
      onAddReview(course.id, { studentId: user.id, rating: userRating, comment: userReview });
      setReviewSubmitted(true);
  };

  const handleAskQuestionSubmit = (question: string, attachment?: string) => {
      if (!askQuestionLesson) return;
      const messageContent = `[Question regarding lesson: ${askQuestionLesson.title}]\n${question}${attachment ? `\n\n📎 Attachment: ${attachment}` : ''}`;
      onSendMessage(course.id, user.id, messageContent, user.id);
      setAskQuestionLesson(null);
      onOpenChat();
  };

  const LessonIcon = ({ type }: { type: Lesson['type'] }) => {
    switch (type) {
      case 'video': return <svg className="w-5 h-5 text-rose-600" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.55a1 1 0 011.45.89V13a1 1 0 01-1.45.89L15 12.11V10zM4 6h11a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V8a2 2 0 01-2-2V8a2 2 0 012-2z" /></svg>;
      case 'text': return <svg className="w-5 h-5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>;
      case 'quiz': return <svg className="w-5 h-5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>;
      default: return null;
    }
  };

  const getOptionLabelClass = (questionIndex: number, option: string) => {
    if (!submittedQuiz) return "text-emerald-900 dark:text-emerald-300 font-medium";
    const isCorrect = option === quiz?.[questionIndex].correctAnswer;
    const isSelected = selectedAnswers[questionIndex] === option;
    if (isCorrect) return "text-emerald-700 dark:text-emerald-400 font-bold";
    if (isSelected && !isCorrect) return "text-rose-700 dark:text-rose-400 line-through";
    return "text-gray-600 dark:text-gray-400";
  };

  const formatTime = (seconds: number) => {
      if (!seconds) return '0m';
      const m = Math.floor(seconds / 60);
      const s = seconds % 60;
      return `${m}m ${s}s`;
  };

  const instructors = allUsers.filter(u => course.instructorIds.includes(u.id)).map(u => u.name.split(' ')[0]).join(', ');

  const buttonClasses = "flex items-center space-x-2 px-6 py-3 bg-emerald-600/90 hover:bg-emerald-600 text-white rounded-2xl shadow-xl transition-all text-sm font-black uppercase tracking-widest backdrop-blur-sm border border-white/10 active:scale-95";

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex flex-col md:flex-row justify-between items-center mb-8 space-y-4 md:space-y-0">
        <button onClick={onBack} className="flex items-center space-x-2 text-emerald-700 dark:text-emerald-400 hover:underline font-black uppercase tracking-widest text-xs">
            <BackIcon className="w-5 h-5" />
            <span>Curriculum</span>
        </button>
        <div className="flex flex-wrap justify-center items-center gap-3">
             {isCourseCompleted && (
                 <button 
                    onClick={() => setShowCertificate(true)}
                    className="flex items-center space-x-2 px-6 py-3 bg-yellow-500/90 text-white rounded-2xl hover:bg-yellow-600 shadow-xl transition-all text-xs font-black uppercase tracking-widest animate-bounce-slow border border-white/20 backdrop-blur-sm"
                 >
                    <AwardIcon className="w-5 h-5" />
                    <span>Certificate</span>
                 </button>
             )}
             <div className="flex items-center space-x-3 glass px-5 py-2.5 rounded-2xl shadow-sm border border-emerald-300/30">
                <span className="text-xs font-black text-emerald-800 dark:text-emerald-300 uppercase tracking-widest">Adaptive Mode</span>
                <button 
                    onClick={handleAdaptiveToggle}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none ${isAdaptiveMode ? 'bg-emerald-600' : 'bg-gray-300 dark:bg-gray-700'}`}
                >
                    <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${isAdaptiveMode ? 'translate-x-6' : 'translate-x-1'}`} />
                </button>
            </div>
            <button 
                onClick={onOpenChat} 
                className={buttonClasses}
            >
                <ChatBubbleLeftRightIcon className="w-4 h-4" />
                <span>Mentors</span>
            </button>
        </div>
      </div>

      <div className="glass rounded-[3rem] shadow-xl overflow-hidden mb-12 border border-white/20">
        <img className="h-72 w-full object-cover" src={course.imageUrl} alt={course.title} />
        <div className="p-10">
          <div className="flex justify-between items-start">
              <div>
                  <h2 className="text-4xl font-black text-emerald-950 dark:text-white tracking-tight leading-tight">{course.title}</h2>
                  <p className="mt-2 text-sm text-emerald-500 font-bold uppercase tracking-widest">Instructors: {instructors}</p>
              </div>
          </div>
          <p className="mt-6 text-emerald-900/80 dark:text-emerald-200/80 leading-relaxed font-medium text-lg">{course.description}</p>
        </div>
        
        {/* Rating Section */}
        <div className="px-10 py-8 glass border-t border-white/20">
            <h3 className="text-xl font-black mb-6 text-emerald-950 dark:text-white uppercase tracking-tight">Post-Module Review</h3>
            {!reviewSubmitted && !course.reviews.some(r => r.studentId === user.id) ? (
                <form onSubmit={handleSubmitReview} className="glass p-6 rounded-[2rem] shadow-inner">
                    <div className="flex items-center mb-6">
                        <span className="mr-4 text-emerald-800 dark:text-emerald-300 font-black uppercase tracking-widest text-xs">Your Rating</span>
                        <div className="flex space-x-1">
                            {[1, 2, 3, 4, 5].map((star) => (
                                <button type="button" key={star} onClick={() => setUserRating(star)} className={`focus:outline-none transition-transform hover:scale-125 ${star <= userRating ? 'text-yellow-400' : 'text-emerald-200'}`}>
                                    <StarIcon solid={true} className="w-8 h-8" />
                                </button>
                            ))}
                        </div>
                    </div>
                    <textarea
                        value={userReview}
                        onChange={(e) => setUserReview(e.target.value)}
                        placeholder="Share your learning experience..."
                        className="w-full p-4 glass-input rounded-2xl mb-6 text-base text-slate-950 dark:text-white placeholder-emerald-400 outline-none"
                        rows={3}
                        required
                    />
                    <button type="submit" className="px-8 py-4 bg-emerald-600/90 text-white text-xs font-black uppercase tracking-widest rounded-xl hover:bg-emerald-700 transition-all shadow-lg active:scale-95 border border-white/10 backdrop-blur-sm">Submit Review</button>
                </form>
            ) : (
                <div className="p-6 glass rounded-[2rem] border border-emerald-200/50 flex items-center shadow-inner">
                    <CheckCircleIcon className="w-8 h-8 mr-4 text-emerald-500" />
                    <span className="text-emerald-700 dark:text-emerald-300 font-bold">Thank you for your feedback! Review recorded.</span>
                </div>
            )}
        </div>

        <div className="px-10 py-10">
          <h3 className="text-2xl font-black mb-8 text-emerald-950 dark:text-white uppercase tracking-tight">Curriculum Breakdown</h3>
          <ul className="space-y-4">
            {course.lessons.map(lesson => {
                const timeSpent = progress?.timeSpent?.[lesson.id] || 0;
                const quizScore = progress?.quizScores?.[lesson.id];
                const isCompleted = completedLessonIds.has(lesson.id);
                const isBookmarked = bookmarkedLessonIds.has(lesson.id);
                const isPlayingThis = playingLessonId === lesson.id;
                
                return (
              <li key={lesson.id} className={`rounded-[2rem] overflow-hidden border transition-all duration-500 ease-in-out ${
                  isPlayingThis ? 'border-rose-500 ring-2 ring-rose-400/50 bg-rose-50/50 dark:bg-rose-900/10' : 
                  isCompleted 
                  ? 'bg-emerald-50/50 dark:bg-emerald-900/20 border-emerald-200/50 dark:border-emerald-800 transform scale-[1.01] shadow-sm' 
                  : 'bg-white/40 dark:bg-white/5 border-white/20 dark:border-white/5 shadow-sm'
              }`}>
                <div 
                    className="p-6 flex items-center justify-between cursor-pointer hover:bg-white/50 dark:hover:bg-white/10 transition-colors"
                    onClick={() => handleToggleExpand(lesson.id)}
                >
                  <div className="flex items-center space-x-4">
                    <div onClick={(e) => { e.stopPropagation(); onToggleLesson(user.id, course.id, lesson.id); }} className="flex items-center cursor-pointer p-1 rounded-full transition-all hover:scale-125">
                         {isCompleted ? (
                             <CheckCircleIcon className="w-8 h-8 text-emerald-600 transition-all duration-300 drop-shadow-sm" />
                         ) : (
                             <div className="w-7 h-7 rounded-xl border-2 border-emerald-300 dark:border-emerald-700 bg-white/50 dark:bg-black/20"></div>
                         )}
                    </div>
                    <LessonIcon type={lesson.type} />
                    <div>
                        <span className={`font-black text-lg block transition-colors duration-300 ${isCompleted ? 'text-emerald-800/60 dark:text-emerald-200/50 line-through' : 'text-emerald-950 dark:text-white'}`}>{lesson.title}</span>
                        <div className="flex items-center space-x-4 text-[10px] text-emerald-600/70 dark:text-emerald-300/70 mt-1 font-black uppercase tracking-widest">
                            <span className="flex items-center"><ClockIcon className="w-3 h-3 mr-1" /> {formatTime(timeSpent)}</span>
                            {quizScore !== undefined && (
                                <span className={`font-black ${quizScore >= 80 ? 'text-emerald-700' : 'text-yellow-600'}`}>
                                    Assessment: {quizScore}%
                                </span>
                            )}
                        </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                       <button
                         onClick={(e) => { e.stopPropagation(); onToggleBookmark(user.id, course.id, lesson.id); }}
                         className={`p-2 rounded-xl transition-all hover:bg-emerald-50 dark:hover:bg-white/10 ${isBookmarked ? 'text-yellow-500 scale-125' : 'text-emerald-300'}`}
                       >
                         <BookmarkIcon className="w-6 h-6" solid={isBookmarked} />
                       </button>
                       
                       <button
                            onClick={(e) => { 
                                e.stopPropagation(); 
                                if (expandedLessonId !== lesson.id) setExpandedLessonId(lesson.id);
                                handleImmersiveReader(lesson); 
                            }}
                            className={`p-2.5 rounded-xl transition-all duration-300 shadow-sm ${
                                isPlayingThis 
                                ? 'bg-rose-600 text-white animate-pulse ring-4 ring-rose-400/20' 
                                : 'bg-emerald-50/50 text-emerald-600 hover:bg-white dark:bg-emerald-800/40 dark:text-emerald-300 dark:hover:bg-emerald-700 border border-emerald-100/30'
                            }`}
                        >
                            {loadingAudio && playingLessonId === lesson.id ? (
                                <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full" />
                            ) : (
                                <SpeakerWaveIcon className="w-5 h-5" />
                            )}
                        </button>

                       <svg className={`w-6 h-6 text-emerald-400 transition-transform duration-500 ${expandedLessonId === lesson.id ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                           <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                       </svg>
                  </div>
                </div>
                
                {/* Expanded Content */}
                {expandedLessonId === lesson.id && (
                    <div className="px-10 pb-10 glass border-t border-white/20 animate-fade-in-up">
                        
                        {isAdaptiveMode ? (
                             <div className="prose prose-sm dark:prose-invert max-w-none py-8">
                                {loadingAdaptive ? (
                                    <div className="space-y-4">
                                        <div className="h-6 bg-emerald-200/30 dark:bg-white/10 rounded-2xl w-3/4 animate-pulse"></div>
                                        <div className="h-6 bg-emerald-200/30 dark:bg-white/10 rounded-2xl w-full animate-pulse"></div>
                                        <div className="h-6 bg-emerald-200/30 dark:bg-white/10 rounded-2xl w-5/6 animate-pulse"></div>
                                        <div className="flex items-center text-emerald-600 space-x-3 text-xs font-black uppercase tracking-widest mt-6">
                                            <SparklesIcon className="w-5 h-5 animate-spin text-rose-500" />
                                            <span>AI Adaptation Engine Initializing...</span>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="glass p-8 rounded-[2.5rem] shadow-inner">
                                         <div className="flex items-center mb-6 text-rose-600 dark:text-rose-400 text-xs font-black uppercase tracking-[0.2em]">
                                            <SparklesIcon className="w-5 h-5 mr-3" />
                                            Optimized for: {user.preferences?.learningStyle || 'Scenario-based'}
                                         </div>
                                        <div className="text-emerald-950 dark:text-emerald-100 leading-relaxed text-lg" dangerouslySetInnerHTML={{ __html: (adaptiveContentCache[lesson.id] || lesson.content).replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br/>') }}></div>
                                    </div>
                                )}
                             </div>
                        ) : (
                            <div className="py-8 text-emerald-950 dark:text-emerald-100 leading-relaxed text-lg font-medium">
                                <p>{lesson.content}</p>
                            </div>
                        )}

                        <div className="flex flex-wrap items-center gap-4 pt-8 border-t border-white/20">
                             <div className="flex items-center space-x-3 glass p-2 rounded-2xl border border-white/30 shadow-sm">
                                <button
                                    onClick={(e) => { e.stopPropagation(); handleImmersiveReader(lesson); }}
                                    className={`flex items-center justify-center h-10 px-6 rounded-xl font-black uppercase tracking-widest text-[10px] transition-all ${
                                        isPlayingThis 
                                            ? 'bg-rose-500 text-white'
                                            : 'bg-emerald-600/90 text-white hover:bg-emerald-600'
                                    }`}
                                 >
                                     {loadingAudio && playingLessonId === lesson.id ? (
                                         <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                                     ) : (
                                         isPlayingThis ? 'Stop' : 'Read Aloud'
                                     )}
                                 </button>
                                 
                                 <select 
                                    value={selectedVoice} 
                                    onChange={(e) => setSelectedVoice(e.target.value)}
                                    className="h-10 text-[10px] font-black uppercase tracking-widest glass-input border-none rounded-xl px-4 text-emerald-900 dark:text-emerald-100 outline-none cursor-pointer"
                                 >
                                     <option value="Kore">Persona: Kore</option>
                                     <option value="Puck">Persona: Puck</option>
                                     <option value="Charon">Persona: Charon</option>
                                     <option value="Fenrir">Persona: Fenrir</option>
                                     <option value="Zephyr">Persona: Zephyr</option>
                                 </select>
                             </div>

                            {lesson.type === 'text' && (
                                <>
                                    <button onClick={(e) => {e.stopPropagation(); handleSummarize(lesson);}} className="flex items-center space-x-2 text-xs font-black uppercase tracking-widest px-6 py-3 glass rounded-2xl hover:bg-white dark:hover:bg-white/10 transition-all border border-emerald-200/50">
                                        <SparklesIcon className="w-4 h-4 text-rose-500" />
                                        <span>{summarizedLessonId === lesson.id && summary ? 'Hide Summary' : 'AI Summary'}</span>
                                    </button>
                                    <button onClick={(e) => {e.stopPropagation(); handleGenerateQuiz(lesson);}} className="flex items-center space-x-2 text-xs font-black uppercase tracking-widest px-6 py-3 glass rounded-2xl hover:bg-white dark:hover:bg-white/10 transition-all border border-emerald-200/50">
                                        <QuestionMarkCircleIcon className="w-4 h-4 text-emerald-600" />
                                        <span>{quizForLessonId === lesson.id && quiz ? 'Hide Quiz' : 'AI Quiz'}</span>
                                    </button>
                                </>
                            )}
                        </div>

                        {summarizedLessonId === lesson.id && (
                        <div className="mt-6 glass p-8 rounded-[2rem] border-l-8 border-emerald-500 shadow-inner animate-fade-in">
                            {loadingSummary ? <p className="italic text-xs font-black uppercase tracking-[0.2em] text-emerald-600 animate-pulse">Summarizing key points...</p> : 
                             summaryError ? <p className="text-sm text-rose-600 font-bold">{summaryError}</p> :
                             <div className="text-emerald-950 dark:text-emerald-100 text-base leading-relaxed" dangerouslySetInnerHTML={{ __html: summary.replace(/\*/g, '•').replace(/\n/g, '<br/>') }}></div>}
                        </div>
                        )}
                        
                        {quizForLessonId === lesson.id && (
                            <div className="mt-6 glass p-8 rounded-[2rem] border-l-8 border-emerald-500 shadow-inner animate-fade-in">
                                {loadingQuiz && <p className="italic text-xs font-black uppercase tracking-[0.2em] text-emerald-600 animate-pulse">Generating custom assessment...</p>}
                                {!loadingQuiz && quiz && (
                                    <div className="space-y-6">
                                        {quiz.map((q, index) => (
                                            <div key={index} className="space-y-4">
                                                <p className="font-black text-emerald-950 dark:text-white text-lg leading-tight">{index + 1}. {q.question}</p>
                                                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pl-2">
                                                    {q.options.map((option, optionIndex) => (
                                                        <label key={optionIndex} className="flex items-center space-x-3 cursor-pointer group">
                                                            <input type="radio" name={`question-${index}`} value={option} checked={selectedAnswers[index] === option} onChange={() => handleAnswerChange(index, option)} disabled={submittedQuiz} className="text-emerald-600 w-5 h-5 focus:ring-emerald-500 glass-input" />
                                                            <span className={`text-sm transition-all group-hover:pl-1 ${getOptionLabelClass(index, option)}`}>{option}</span>
                                                        </label>
                                                    ))}
                                                </div>
                                            </div>
                                        ))}
                                        {!submittedQuiz && ( <button onClick={handleSubmitQuiz} className="mt-8 px-10 py-4 bg-emerald-600 text-white text-xs font-black uppercase tracking-widest rounded-xl hover:bg-emerald-700 transition-all shadow-xl disabled:bg-gray-400 active:scale-95" disabled={Object.keys(selectedAnswers).length !== quiz.length}>Verify Knowledge</button>)}
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                )}
              </li>
            )})}
          </ul>
        </div>
      </div>

      {showPrefModal && (
          <LearningPreferencesModal 
            currentPreferences={user.preferences}
            onSave={handleSavePreferences}
            onClose={() => setShowPrefModal(false)}
          />
      )}

      {showCertificate && (
          <CertificateModal 
            studentName={user.displayName || user.name.split(' (')[0]}
            courseTitle={course.title}
            completionDate={new Date().toLocaleDateString()}
            instructors={allUsers.filter(u => course.instructorIds.includes(u.id)).map(u => u.name.split(' (')[0])}
            onClose={() => setShowCertificate(false)}
          />
      )}

      {askQuestionLesson && (
          <AskInstructorModal 
            course={course}
            lesson={askQuestionLesson}
            onClose={() => setAskQuestionLesson(null)}
            onSubmit={handleAskQuestionSubmit}
          />
      )}
    </div>
  );
};

export default CourseDetail;