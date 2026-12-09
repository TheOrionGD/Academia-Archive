package com.idianfuture.argovisum.presentation.profile.setup

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumProgressBar
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumTextField
import com.idianfuture.argovisum.ui.theme.*

@Composable
fun ProfileSetupScreen(navController: NavHostController) {
    var currentStep by remember { mutableStateOf(0) }
    val totalSteps = 3

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(modifier = Modifier.fillMaxSize()) {
            // Header
            ProfileSetupHeader(
                currentStep = currentStep,
                totalSteps = totalSteps,
                onSkip = {
                    navController.navigate(Route.Home.route) {
                        popUpTo(Route.ProfileSetup.route) { inclusive = true }
                    }
                }
            )

            // Content
            Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                AnimatedContent(
                    targetState = currentStep,
                    transitionSpec = {
                        slideInHorizontally(initialOffsetX = { if (targetState > initialState) 1000 else -1000 }) togetherWith
                                slideOutHorizontally(targetOffsetX = { if (targetState > initialState) -1000 else 1000 })
                    }
                ) { step ->
                    when (step) {
                        0 -> AcademicDetailsStep()
                        1 -> DomainSelectionStep()
                        2 -> GoalsSelectionStep()
                        else -> AcademicDetailsStep()
                    }
                }
            }

            // Footer
            ProfileSetupFooter(
                currentStep = currentStep,
                totalSteps = totalSteps,
                onNext = { if (currentStep < totalSteps - 1) currentStep++ },
                onPrevious = { if (currentStep > 0) currentStep-- },
                onFinish = {
                    navController.navigate(Route.Home.route) {
                        popUpTo(Route.ProfileSetup.route) { inclusive = true }
                    }
                }
            )
        }
    }
}

@Composable
private fun ProfileSetupHeader(
    currentStep: Int,
    totalSteps: Int,
    onSkip: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(SurfaceDark)
            .padding(horizontal = 24.dp, vertical = 20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "Complete Your Profile",
                fontSize = 16.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite
            )
            Text(
                text = "Skip",
                fontSize = 12.sp,
                color = MagentaNeon,
                modifier = Modifier
                    .clickable(onClick = onSkip)
                    .padding(8.dp)
            )
        }

        ArgovisumProgressBar(
            progress = (currentStep + 1) / totalSteps.toFloat()
        )
    }
}

@Composable
private fun AcademicDetailsStep() {
    var degree by remember { mutableStateOf("") }
    var institution by remember { mutableStateOf("") }
    var year by remember { mutableStateOf("") }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text(
            text = "Academic Details",
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold,
            color = TextWhite
        )

        ArgovisumTextField(
            value = degree,
            onValueChange = { degree = it },
            placeholder = "e.g., B.Tech, B.Sc"
        )

        ArgovisumTextField(
            value = institution,
            onValueChange = { institution = it },
            placeholder = "University Name"
        )

        ArgovisumTextField(
            value = year,
            onValueChange = { year = it },
            placeholder = "e.g., 3rd Year"
        )
    }
}

@Composable
private fun DomainSelectionStep() {
    var selectedDomains by remember { mutableStateOf(setOf<String>()) }

    val domains = listOf(
        "Circuits", "Robotics", "CS & IT", "Mechanical & Civil"
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text(
            text = "Select Your Domains",
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold,
            color = TextWhite
        )

        domains.forEach { domain ->
            DomainSelectionCard(
                domain = domain,
                isSelected = selectedDomains.contains(domain),
                onSelect = {
                    selectedDomains = if (selectedDomains.contains(domain)) {
                        selectedDomains - domain
                    } else {
                        selectedDomains + domain
                    }
                }
            )
        }
    }
}

@Composable
private fun GoalsSelectionStep() {
    var selectedGoal by remember { mutableStateOf<String?>(null) }

    val goals = listOf(
        "Quick Mastery",
        "Deep Understanding",
        "Competitive Ranking"
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text(
            text = "Learning Goals",
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold,
            color = TextWhite
        )

        goals.forEach { goal ->
            GoalSelectionCard(
                goal = goal,
                isSelected = selectedGoal == goal,
                onSelect = { selectedGoal = goal }
            )
        }
    }
}

@Composable
private fun DomainSelectionCard(
    domain: String,
    isSelected: Boolean,
    onSelect: () -> Unit
) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .height(60.dp)
            .background(
                if (isSelected) CyanNeon.copy(alpha = 0.2f) else SurfaceDark,
                shape = androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
            )
            .border(
                2.dp,
                if (isSelected) CyanNeon else TextDarkGray.copy(alpha = 0.3f),
                androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
            )
            .clickable(onClick = onSelect)
            .padding(16.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = domain,
            fontSize = 16.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextWhite
        )
    }
}

@Composable
private fun GoalSelectionCard(
    goal: String,
    isSelected: Boolean,
    onSelect: () -> Unit
) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .height(60.dp)
            .background(
                if (isSelected) MagentaNeon.copy(alpha = 0.2f) else SurfaceDark,
                shape = androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
            )
            .border(
                2.dp,
                if (isSelected) MagentaNeon else TextDarkGray.copy(alpha = 0.3f),
                androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
            )
            .clickable(onClick = onSelect)
            .padding(16.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = goal,
            fontSize = 16.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextWhite
        )
    }
}

@Composable
private fun ProfileSetupFooter(
    currentStep: Int,
    totalSteps: Int,
    onNext: () -> Unit,
    onPrevious: () -> Unit,
    onFinish: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(SurfaceDark)
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        ArgovisumButton(
            text = if (currentStep == totalSteps - 1) "Complete" else "Next",
            onClick = { if (currentStep == totalSteps - 1) onFinish() else onNext() }
        )

        if (currentStep > 0) {
            Text(
                text = "← Previous",
                fontSize = 14.sp,
                color = TextGray,
                modifier = Modifier
                    .align(Alignment.CenterHorizontally)
                    .clickable(onClick = onPrevious)
                    .padding(8.dp)
            )
        }
    }
}

