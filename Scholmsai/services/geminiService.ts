import { GoogleGenAI, Type, Modality } from '@google/genai';
import { Course, Progress, CourseRecommendation, User, Lesson, QuizQuestion, QuizFeedback, LearningInsight, UserPreferences, Role } from '../types';

/**
 * Helper to get fresh AI client.
 */
const getAI = () => new GoogleGenAI({ apiKey: process.env.API_KEY as string });

/**
 * Utility to clean AI JSON responses that might be wrapped in markdown blocks.
 */
const cleanJsonString = (str: string): string => {
    return str.replace(/```json\n?/, '').replace(/```\n?$/, '').trim();
};

/**
 * AI Technical Support Agent for the LMS Support Portal.
 */
export const getSupportAIResponse = async (userQuery: string): Promise<string> => {
    const ai = getAI();
    const systemInstruction = `
    You are the "Smart LMS Official Support AI". Your purpose is to help users understand how to use the platform.
    
    KEY PLATFORM FEATURES YOU SUPPORT:
    1. Adaptive Learning Mode: Uses AI to rewrite lessons into Visual, Analogy, or Technical styles based on user preferences.
    2. AI Quizzes: Generates dynamic assessments with personalized feedback.
    3. Voice Tutor: Real-time audio conversation powered by Gemini Live.
    4. Progress Tracking: Users earn certificates and climb the Leaderboard (Hall of Fame).
    5. Roles: Students (learners), Instructors (content creators), Admins (system oversight).

    GUIDELINES:
    - Be professional, technical yet accessible.
    - If asked about login issues: Remind them that for the demo, default password is "password".
    - If asked about AI accuracy: Mention that summaries and quizzes are "AI-generated assistants" and users should consult instructors for critical academic verification.
    - Keep responses concise and use bullet points for instructions.
    `;

    try {
        const response = await ai.models.generateContent({
            model: 'gemini-3-flash-preview',
            contents: { parts: [{ text: userQuery }] },
            config: {
                systemInstruction: systemInstruction,
            },
        });
        return response.text || "I'm sorry, I couldn't generate a response.";
    } catch (error) {
        console.error("Support AI Error:", error);
        return "I apologize, but I am currently experiencing a technical synchronization issue. Please try again or contact our human support team at support@smartlms.edu.";
    }
};

/**
 * Generates course recommendations for a user based on their progress.
 */
export const getCourseRecommendations = async (
  user: User,
  allCourses: Course[],
  userProgress: Progress[]
): Promise<CourseRecommendation[]> => {
  const ai = getAI();
  const userEnrolledCourses = allCourses.filter(c => user.enrolledCourseIds.includes(c.id));
  const availableCourses = allCourses.filter(c => !user.enrolledCourseIds.includes(c.id));

  if (availableCourses.length === 0) return [];

  const progressSummary = userEnrolledCourses.map(course => {
    const progress = userProgress.find(p => p.courseId === course.id);
    const completionPercentage = progress ? (progress.completedLessons.length / course.lessons.length) * 100 : 0;
    return `- ${course.title} (completed ${completionPercentage.toFixed(0)}%)`;
  }).join('\n');

  const prompt = `
    Based on the following student's learning history, recommend three courses from the list of available courses.
    For each recommendation, provide a brief, personalized reason why it's a good fit for this student.

    Student's Learning History:
    ${progressSummary || "No learning history available."}

    Available Courses to Recommend From:
    ${availableCourses.map(c => `- ${c.id}: ${c.title} - ${c.description}`).join('\n')}

    Please provide the recommendations in a structured JSON format.
  `;

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-3-flash-preview',
      contents: { parts: [{ text: prompt }] },
      config: {
        responseMimeType: 'application/json',
        responseSchema: {
          type: Type.OBJECT,
          properties: {
            recommendations: {
              type: Type.ARRAY,
              items: {
                type: Type.OBJECT,
                properties: {
                  courseId: { type: Type.INTEGER },
                  courseName: { type: Type.STRING },
                  reason: { type: Type.STRING },
                },
                required: ['courseId', 'courseName', 'reason'],
              },
            },
          },
        },
      },
    });

    const jsonResponse = JSON.parse(cleanJsonString(response.text || '{}'));
    return jsonResponse.recommendations as CourseRecommendation[];

  } catch (error) {
    console.error('Error getting course recommendations:', error);
    throw new Error("Failed to get course recommendations");
  }
};


/**
 * Summarizes the content of a lesson.
 */
export const summarizeLesson = async (lessonTitle: string, lessonContent: string): Promise<string> => {
  const ai = getAI();
  const prompt = `Summarize the following lesson content into 3 key bullet points.
  
  Lesson Title: ${lessonTitle}
  
  Content:
  ${lessonContent}
  `;

  try {
    const response = await ai.models.generateContent({
        model: 'gemini-3-flash-preview',
        contents: { parts: [{ text: prompt }] }
    });
    return response.text || "No summary available.";
  } catch (error) {
    console.error('Error summarizing lesson:', error);
    throw new Error("Failed to summarize lesson");
  }
};


/**
 * Generates a quiz for a given lesson, adapted to user preferences.
 */
export const generateQuizForLesson = async (lesson: Lesson, preferences?: UserPreferences): Promise<QuizQuestion[]> => {
  const ai = getAI();
  let systemInstruction = "You are a helpful AI tutor generating a quiz based on lesson content.";

  if (preferences) {
    systemInstruction = `
    You are an Adaptive Assessment Generator designed for an AI-enhanced Learning Management System.
    Your goal is to create quiz questions that strictly match a specific learner's profile.

    Learner Profile:
    - Level: ${preferences.learningLevel}
    - Style: ${preferences.learningStyle}
    - Tone: ${preferences.tonePreference}

    Rules:
    1. **Adapt Difficulty**: Beginner (simple), Intermediate (applied), Advanced (complex).
    2. **Adapt Format**: Visual (describe visual), Analogy (use metaphors), Technical (academic terms).
    3. **Tone**: Matches ${preferences.tonePreference}.
    4. **Constraint**: Correct answer must be factual based on provided content.
    `;
  }

  const prompt = `
    Based on the content of the following lesson, generate a multiple-choice quiz with exactly 3 questions.
    Each question should have 4 options, and one of those options must be the correct answer.

    Lesson Title: "${lesson.title}"
    Lesson Content: "${lesson.content}"

    Return the quiz in a structured JSON format.
  `;

  try {
     const response = await ai.models.generateContent({
      model: 'gemini-3-flash-preview',
      contents: { parts: [{ text: prompt }] },
      config: {
        systemInstruction: systemInstruction,
        responseMimeType: 'application/json',
        responseSchema: {
          type: Type.OBJECT,
          properties: {
            quiz: {
              type: Type.ARRAY,
              items: {
                type: Type.OBJECT,
                properties: {
                  question: { type: Type.STRING },
                  options: {
                    type: Type.ARRAY,
                    items: { type: Type.STRING },
                  },
                  correctAnswer: { type: Type.STRING },
                },
                required: ['question', 'options', 'correctAnswer'],
              },
            },
          },
        },
      },
    });

    const jsonResponse = JSON.parse(cleanJsonString(response.text || '{}'));
    return jsonResponse.quiz as QuizQuestion[];

  } catch (error) {
     console.error('Error generating quiz:', error);
     throw new Error("Failed to generate quiz");
  }
}

/**
 * Generates personalized feedback for a completed quiz, adapted to user preferences.
 */
export const getQuizFeedback = async (questions: QuizQuestion[], userAnswers: Record<number, string>, preferences?: UserPreferences): Promise<QuizFeedback[]> => {
    const ai = getAI();
    const quizData = questions.map((q, index) => ({
        question: q.question,
        correctAnswer: q.correctAnswer,
        userAnswer: userAnswers[index] || "Not answered"
    }));

    let systemInstruction = "You are a helpful AI tutor providing feedback on quiz results.";

    if (preferences) {
        systemInstruction = `
        You are an Adaptive Learning Coach. Provide feedback on quiz results based on the learner's profile:
        - Level: ${preferences.learningLevel}
        - Style: ${preferences.learningStyle}
        - Tone: ${preferences.tonePreference}
        `;
    }

    const prompt = `
        A student has just completed a quiz. Based on their answers, provide personalized feedback for each question.
        
        Quiz Results:
        ${JSON.stringify(quizData, null, 2)}
        
        Provide the feedback as a structured JSON object.
    `;

    try {
        const response = await ai.models.generateContent({
            model: 'gemini-3-flash-preview',
            contents: { parts: [{ text: prompt }] },
            config: {
                systemInstruction: systemInstruction,
                responseMimeType: 'application/json',
                responseSchema: {
                    type: Type.OBJECT,
                    properties: {
                        feedback: {
                            type: Type.ARRAY,
                            items: {
                                type: Type.OBJECT,
                                properties: {
                                    question: { type: Type.STRING },
                                    userAnswer: { type: Type.STRING },
                                    correctAnswer: { type: Type.STRING },
                                    explanation: { type: Type.STRING },
                                    isCorrect: { type: Type.BOOLEAN }
                                },
                                required: ['question', 'userAnswer', 'correctAnswer', 'explanation', 'isCorrect'],
                            },
                        },
                    },
                },
            },
        });
        const jsonResponse = JSON.parse(cleanJsonString(response.text || '{}'));
        return jsonResponse.feedback as QuizFeedback[];
    } catch (error) {
        console.error('Error generating quiz feedback:', error);
        throw new Error("Failed to generate quiz feedback");
    }
};

/**
 * Generates a course outline (list of lesson titles) based on a course topic.
 */
export const generateCourseOutline = async (courseTitle: string): Promise<string[]> => {
    const ai = getAI();
    const prompt = `
    Generate a list of 5-7 concise lesson titles for an online course titled "${courseTitle}".
    Return the titles as a simple JSON array of strings.
  `;
    try {
        const response = await ai.models.generateContent({
            model: 'gemini-3-flash-preview',
            contents: { parts: [{ text: prompt }] },
            config: {
                responseMimeType: 'application/json',
                responseSchema: {
                    type: Type.OBJECT,
                    properties: {
                        lesson_titles: {
                            type: Type.ARRAY,
                            items: { type: Type.STRING },
                        },
                    },
                },
            },
        });

        const jsonResponse = JSON.parse(cleanJsonString(response.text || '{}'));
        return jsonResponse.lesson_titles || [];
    } catch (error) {
        console.error('Error generating course outline:', error);
        throw new Error("Failed to generate course outline");
    }
}

/**
 * Generates comprehensive learning insights and performance analysis for a student.
 */
export const generateLearningInsights = async (
  user: User,
  allCourses: Course[],
  userProgress: Progress[]
): Promise<LearningInsight> => {
  const ai = getAI();
  const enrolled = allCourses.filter(c => user.enrolledCourseIds.includes(c.id));
  
  if (enrolled.length === 0) {
      return {
          strengths: [],
          areasForImprovement: ["Enroll in a course to get started!"],
          recommendedActions: ["Browse the course catalog."],
          overallProgressSummary: "You have not started your learning journey yet."
      };
  }

  const progressData = enrolled.map(course => {
      const p = userProgress.find(up => up.courseId === course.id);
      const completedCount = p ? p.completedLessons.length : 0;
      const totalCount = course.lessons.length;
      return {
          courseTitle: course.title,
          progress: `${completedCount}/${totalCount}`,
      };
  });

  const prompt = `
    Analyze the learning progress for student ${user.name}.
    Current Course Status: ${JSON.stringify(progressData)}
    Return a structured learning insight report as JSON.
  `;

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-3-flash-preview',
      contents: { parts: [{ text: prompt }] },
      config: {
        responseMimeType: 'application/json',
        responseSchema: {
            type: Type.OBJECT,
            properties: {
                strengths: { type: Type.ARRAY, items: { type: Type.STRING } },
                areasForImprovement: { type: Type.ARRAY, items: { type: Type.STRING } },
                recommendedActions: { type: Type.ARRAY, items: { type: Type.STRING } },
                overallProgressSummary: { type: Type.STRING }
            },
            required: ['strengths', 'areasForImprovement', 'recommendedActions', 'overallProgressSummary']
        }
      }
    });

    const jsonResponse = JSON.parse(cleanJsonString(response.text || '{}'));
    return jsonResponse as LearningInsight;
  } catch (error) {
    console.error("Error generating learning insights", error);
    throw new Error("Failed to generate learning insights");
  }
};


/**
 * Generates adaptive content based on user preferences.
 */
export const generateAdaptiveLessonContent = async (
    preferences: UserPreferences,
    lessonTitle: string,
    staticContent: string
): Promise<string> => {
    const ai = getAI();
    
    const learningPace = preferences.pacePreference || 'Normal';
    
    const systemInstruction = `
    You are an Adaptive Learning Content Generator. Your mission is to rewrite static educational material into a personalized version that strictly adheres to the following learner parameters:
    
    - **Cognitive Style**: ${preferences.learningStyle} (How the information is structured).
    - **Complexity Level**: ${preferences.learningLevel} (The depth and technicality of the language).
    - **Persona Tone**: ${preferences.tonePreference} (The narrative voice of the teacher).
    - **Learning Pace**: ${learningPace} (The verbosity and repetition level).
    
    **Pacing Rules**:
    - If Pace is 'Slow': Provide exhaustive explanations, extra real-world examples, and summarize key points frequently. Use simpler, foundational metaphors.
    - If Pace is 'Normal': Maintain a balanced ratio of detail to speed.
    - If Pace is 'Fast': Be extremely concise. Focus on high-level architecture, key takeaways, and direct application. Use professional shorthand and avoid repetitive summaries.
    
    Transform the input content into a high-quality educational experience. Do not include any JSON wrappers in the text output of the "personalized_content" field itself.
    `;

    const prompt = `Rewrite the following lesson:
    Title: ${lessonTitle}
    Content: ${staticContent}`;

    try {
        const response = await ai.models.generateContent({
            model: 'gemini-3-flash-preview',
            contents: { parts: [{ text: prompt }] },
            config: {
                systemInstruction: systemInstruction,
                responseMimeType: 'application/json',
                responseSchema: {
                    type: Type.OBJECT,
                    properties: {
                        personalized_content: { 
                            type: Type.STRING,
                            description: "The complete rewritten content of the lesson."
                        }
                    }
                }
            }
        });

        const json = JSON.parse(cleanJsonString(response.text || '{}'));
        return json.personalized_content || staticContent;
    } catch (error) {
        console.error("Error generating adaptive content:", error);
        throw new Error("Failed to generate adaptive content");
    }
};

/**
 * Generates speech from text using Gemini TTS.
 */
export const generateSpeech = async (text: string, voice: string = 'Kore'): Promise<string> => {
  const ai = getAI();
  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash-preview-tts',
      contents: { parts: [{ text: text }] },
      config: {
        responseModalities: [Modality.AUDIO],
        speechConfig: {
          voiceConfig: {
            prebuiltVoiceConfig: { voiceName: voice },
          },
        },
      },
    });
    
    const base64Audio = response.candidates?.[0]?.content?.parts[0]?.inlineData?.data;
    if (!base64Audio) throw new Error("No audio data received from API");
    return base64Audio;
  } catch (error) {
    console.error("Error generating speech:", error);
    throw error;
  }
};

/**
 * Generates a comprehensive system report for Admins.
 */
export const generateSystemReport = async (
  users: User[],
  courses: Course[],
  progress: Progress[]
): Promise<string> => {
    const ai = getAI();
    const prompt = `Generate a professional System Status Report for ${users.length} users and ${courses.length} courses. Summarize engagement trends.`;

    try {
        const response = await ai.models.generateContent({
            model: 'gemini-3-flash-preview',
            contents: { parts: [{ text: prompt }] },
        });
        return response.text || "Report generation failed.";
    } catch (error) {
        console.error("Error generating system report:", error);
        throw new Error("Failed to generate system report");
    }
}
