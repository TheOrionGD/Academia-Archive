package com.idianfuture.argovisum.presentation.leaderboard.filters

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FilterBottomSheet(
    onDismissRequest: () -> Unit,
    onApplyFilters: (timeRange: String, domain: String) -> Unit,
    sheetState: SheetState
) {
    var selectedTime by remember { mutableStateOf("Weekly") }
    var selectedDomain by remember { mutableStateOf("CS & IT") }

    val timeOptions = listOf("Weekly", "Monthly", "All-Time")
    val domainOptions = listOf("CS & IT", "Robotics", "Circuits", "Mechanical & Civil")

    ModalBottomSheet(
        onDismissRequest = onDismissRequest,
        sheetState = sheetState,
        containerColor = SurfaceDark,
        shape = RoundedCornerShape(topStart = 20.dp, topEnd = 20.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            Text(
                text = "Filter Leaderboard",
                fontSize = 18.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite
            )

            // Time Range Filters
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(text = "TIME RANGE", fontSize = 11.sp, color = TextDarkGray, fontWeight = FontWeight.Bold)
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    timeOptions.forEach { option ->
                        val isSelected = selectedTime == option
                        FilterChip(
                            text = option,
                            isSelected = isSelected,
                            onClick = { selectedTime = option },
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }

            // Domain Filters
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(text = "DOMAIN DISCIPLINE", fontSize = 11.sp, color = TextDarkGray, fontWeight = FontWeight.Bold)
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    domainOptions.take(2).forEach { option ->
                        val isSelected = selectedDomain == option
                        FilterChip(
                            text = option,
                            isSelected = isSelected,
                            onClick = { selectedDomain = option },
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    domainOptions.drop(2).forEach { option ->
                        val isSelected = selectedDomain == option
                        FilterChip(
                            text = option,
                            isSelected = isSelected,
                            onClick = { selectedDomain = option },
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }

            Spacer(modifier = Modifier.height(10.dp))

            // Action Button
            ArgovisumButton(
                text = "Apply Filters",
                onClick = {
                    onApplyFilters(selectedTime, selectedDomain)
                    onDismissRequest()
                }
            )
        }
    }
}

@Composable
private fun FilterChip(
    text: String,
    isSelected: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .height(44.dp)
            .background(
                if (isSelected) CyanNeon.copy(alpha = 0.15f) else SurfaceDark,
                RoundedCornerShape(8.dp)
            )
            .border(
                width = 1.dp,
                color = if (isSelected) CyanNeon else TextDarkGray.copy(alpha = 0.3f),
                shape = RoundedCornerShape(8.dp)
            )
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = text,
            color = if (isSelected) CyanNeon else TextWhite,
            fontSize = 13.sp,
            fontWeight = FontWeight.SemiBold
        )
    }
}
