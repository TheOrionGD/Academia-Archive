package com.idianfuture.argovisum.presentation.quiz.arena

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*
import kotlinx.coroutines.delay

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.quiz.QuizViewModel
import com.idianfuture.argovisum.domain.models.Quiz

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuizArenaScreen(
    navController: NavHostController,
    algorithmId: String? = "quick_sort",
    viewModel: QuizViewModel = viewModel()
) {
    LaunchedEffect(algorithmId) {
        viewModel.loadQuestions(algorithmId ?: "quick_sort")
    }

    val questionsState = viewModel.questions.collectAsState()
    val quizQuestions = questionsState.value
    val currentQuestionIdxState = viewModel.currentQuestionIndex.collectAsState()
    val currentQuestionIdx = currentQuestionIdxState.value
    val selectedOptionState = viewModel.selectedAnswerIndex.collectAsState()
    val selectedOption = selectedOptionState.value
    val isSubmittedState = viewModel.isSubmitted.collectAsState()
    val isSubmitted = isSubmittedState.value
    val correctAnswersCountState = viewModel.correctAnswersCount.collectAsState()
    val correctAnswersCount = correctAnswersCountState.value
    val isQuizFinishedState = viewModel.isQuizFinished.collectAsState()
    val isQuizFinished = isQuizFinishedState.value

    var timerSeconds by remember { mutableStateOf(45) }

    LaunchedEffect(isQuizFinished) {
        if (isQuizFinished) {
            navController.navigate("quiz_results/$algorithmId")
        }
    }

    if (quizQuestions.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(DarkBG),
            contentAlignment = Alignment.Center
        ) {
            CircularProgressIndicator(color = CyanNeon)
        }
        return
    }

    val currentQuestion = quizQuestions[currentQuestionIdx]

    // Countdown Timer
    LaunchedEffect(currentQuestionIdx, isSubmitted) {
        if (!isSubmitted) {
            timerSeconds = 45
            while (timerSeconds > 0) {
                delay(1000)
                timerSeconds--
            }
            viewModel.submitAnswer()
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier.fillMaxSize()
        ) {
            // Header
            TopAppBar(
                title = {
                    Text(
                        text = "Quiz Arena",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextWhite
                    )
                },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Back",
                            tint = CyanNeon
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = SurfaceDark)
            )

            // Content
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Progress and Timer Row
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Question ${currentQuestionIdx + 1} of ${quizQuestions.size}",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextWhite
                    )
                    Text(
                        text = "Time Left: 00:${timerSeconds.toString().padStart(2, '0')}",
                        fontSize = 13.sp,
                        color = if (timerSeconds < 10) ErrorRed else CyanNeon,
                        fontWeight = FontWeight.Bold
                    )
                }

                // Question Display Card
                ArgovisumCard(borderColor = PurpleNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp)
                    ) {
                        Text(
                            text = currentQuestion.question,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = TextWhite,
                            lineHeight = 22.sp
                        )
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Options list
                currentQuestion.options.forEachIndexed { idx, option ->
                    val isSelected = selectedOption == idx
                    val isCorrect = idx == currentQuestion.correctOptionIndex

                    val cardBorderColor = when {
                        isSubmitted && isCorrect -> SuccessGreen
                        isSubmitted && isSelected -> ErrorRed
                        isSelected -> CyanNeon
                        else -> TextDarkGray.copy(alpha = 0.3f)
                    }

                    val cardBgColor = when {
                        isSubmitted && isCorrect -> SuccessGreen.copy(alpha = 0.15f)
                        isSubmitted && isSelected -> ErrorRed.copy(alpha = 0.15f)
                        isSelected -> CyanNeon.copy(alpha = 0.15f)
                        else -> SurfaceDark
                    }

                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(cardBgColor, RoundedCornerShape(12.dp))
                            .border(1.dp, cardBorderColor, RoundedCornerShape(12.dp))
                            .clickable(enabled = !isSubmitted) { viewModel.selectAnswer(idx) }
                            .padding(16.dp)
                    ) {
                        Row(
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "${('A' + idx)})",
                                color = if (isSelected) CyanNeon else TextGray,
                                fontWeight = FontWeight.Bold,
                                fontSize = 14.sp
                            )
                            Text(
                                text = option,
                                color = TextWhite,
                                fontSize = 14.sp
                            )
                        }
                    }
                }

                // Explanation Block if submitted
                if (isSubmitted) {
                    Spacer(modifier = Modifier.height(10.dp))
                    ArgovisumCard(borderColor = if (selectedOption == currentQuestion.correctOptionIndex) SuccessGreen else ErrorRed) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Text(
                                text = if (selectedOption == currentQuestion.correctOptionIndex) "Correct Explanation" else "Incorrect Explanation",
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = if (selectedOption == currentQuestion.correctOptionIndex) SuccessGreen else ErrorRed
                            )
                            Text(
                                text = currentQuestion.explanation,
                                fontSize = 12.sp,
                                color = TextGray,
                                lineHeight = 18.sp
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Submit/Next Actions
                if (!isSubmitted) {
                    ArgovisumButton(
                        text = "Submit Answer",
                        onClick = {
                            viewModel.submitAnswer()
                        },
                        enabled = selectedOption != null
                    )
                } else {
                    ArgovisumButton(
                        text = if (currentQuestionIdx < quizQuestions.size - 1) "Next Question" else "Finish Quiz",
                        onClick = {
                            viewModel.nextQuestion()
                        }
                    )
                }
            }
        }
    }
}
