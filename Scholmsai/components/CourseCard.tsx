import React from 'react';
import { Course, User } from '../types';
import { StarIcon, AwardIcon, BookOpenIcon } from './icons';

interface CourseCardProps {
  course: Course;
  allUsers?: User[]; 
  onClick: (event: React.MouseEvent) => void;
  children?: React.ReactNode;
  progress?: number; 
}

const CourseCard: React.FC<CourseCardProps> = ({ course, allUsers, onClick, children, progress = 0 }) => {
  const avgRating = course.reviews && course.reviews.length > 0 
    ? (course.reviews.reduce((acc, r) => acc + r.rating, 0) / course.reviews.length).toFixed(1) 
    : null;

  const instructorNames = allUsers 
    ? allUsers.filter(u => course.instructorIds.includes(u.id))
        .map(u => u.name.replace(/ \(.+\)/, ''))
        .join(', ')
    : 'Unknown Instructor';

  const isCompleted = progress === 100;

  return (
    <div 
        onClick={onClick} 
        className={`bg-white dark:bg-emerald-900/40 rounded-3xl shadow-[0_4px_20px_rgba(0,0,0,0.03)] overflow-hidden transform transition-all duration-500 ease-out cursor-pointer flex flex-col h-full group relative border border-emerald-100 dark:border-emerald-800/50
            ${isCompleted 
            ? 'ring-2 ring-rose-400/50 dark:ring-rose-500/30' 
            : 'hover:shadow-[0_20px_40px_rgba(5,150,105,0.1)] hover:-translate-y-2'}
        `}
    >
      <div className="relative overflow-hidden h-52 w-full">
          <img 
            className="h-full w-full object-cover transform group-hover:scale-105 transition-transform duration-1000 ease-in-out" 
            src={course.imageUrl} 
            alt={course.title} 
          />
          <div className="absolute inset-0 bg-gradient-to-t from-emerald-950/80 via-emerald-900/20 to-transparent opacity-80 group-hover:opacity-90 transition-opacity duration-500"></div>
          
          <div className="absolute top-4 right-4 flex gap-2">
            {avgRating && (
                <div className="bg-white/95 dark:bg-emerald-950/95 backdrop-blur-md px-2.5 py-1.5 rounded-2xl flex items-center shadow-lg border border-white/20">
                    <StarIcon solid className="w-3.5 h-3.5 text-yellow-500 mr-1.5" />
                    <span className="text-xs font-black text-emerald-950 dark:text-white">{avgRating}</span>
                </div>
            )}
          </div>

          {isCompleted && (
              <div className="absolute top-4 left-4 bg-rose-500 text-white px-3 py-1.5 rounded-2xl flex items-center shadow-lg border border-rose-400/30 animate-fade-in-up">
                  <AwardIcon className="w-4 h-4 mr-1.5" />
                  <span className="text-[10px] font-black uppercase tracking-wider">Mastered</span>
              </div>
          )}

          <div className="absolute bottom-4 left-5 right-5">
              <div className="flex items-center text-white/80 text-[10px] font-bold uppercase tracking-[0.2em] mb-1">
                  <BookOpenIcon className="w-3 h-3 mr-1.5 text-emerald-400" />
                  {course.lessons.length} Modules
              </div>
              <h4 className="text-lg font-black text-white leading-tight line-clamp-2 drop-shadow-sm group-hover:text-emerald-300 transition-colors">{course.title}</h4>
          </div>
      </div>

      <div className="p-6 flex flex-col flex-grow relative bg-white dark:bg-emerald-900/20">
        <p className="text-emerald-600 dark:text-emerald-400 text-[10px] font-black mb-3 uppercase tracking-widest flex items-center">
            <span className="w-4 h-0.5 bg-emerald-600 dark:bg-emerald-400 mr-2 rounded-full"></span>
            {instructorNames}
        </p>
        <p className="text-emerald-800/70 dark:text-emerald-400/60 text-sm mb-6 flex-grow line-clamp-2 leading-relaxed font-medium">
            {course.description}
        </p>
        <div className="mt-auto z-10 relative">
          {children}
        </div>
      </div>
    </div>
  );
};

export default CourseCard;