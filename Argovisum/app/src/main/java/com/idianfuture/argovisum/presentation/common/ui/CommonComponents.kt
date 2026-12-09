package com.idianfuture.argovisum.presentation.common.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.idianfuture.argovisum.ui.theme.*

// ========== PRIMARY BUTTON ==========
@Composable
fun ArgovisumButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    isLoading: Boolean = false
) {
    Button(
        onClick = onClick,
        modifier = modifier
            .height(50.dp)
            .fillMaxWidth()
            .background(
                if (enabled) {
                    androidx.compose.ui.graphics.Brush.horizontalGradient(
                        colors = listOf(CyanNeon, MagentaNeon)
                    )
                } else {
                    androidx.compose.ui.graphics.Brush.horizontalGradient(
                        colors = listOf(CyanNeon.copy(alpha = 0.5f), MagentaNeon.copy(alpha = 0.5f))
                    )
                },
                shape = RoundedCornerShape(16.dp)
            ),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent,
            disabledContainerColor = Color.Transparent
        ),
        enabled = enabled && !isLoading,
        shape = RoundedCornerShape(16.dp),
        contentPadding = PaddingValues()
    ) {
        if (isLoading) {
            CircularProgressIndicator(
                modifier = Modifier.size(24.dp),
                color = DarkBG,
                strokeWidth = 2.dp
            )
        } else {
            Text(
                text = text,
                fontSize = 16.sp,
                color = Color(0xFF0F0F1A),
                fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
            )
        }
    }
}

// ========== SECONDARY BUTTON ==========
@Composable
fun ArgovisumSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Button(
        onClick = onClick,
        modifier = modifier
            .height(50.dp)
            .fillMaxWidth()
            .border(1.dp, CyanNeon, RoundedCornerShape(16.dp)),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent
        ),
        shape = RoundedCornerShape(16.dp)
    ) {
        Text(
            text = text,
            fontSize = 16.sp,
            color = CyanNeon,
            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
        )
    }
}

// ========== TEXT INPUT FIELD ==========
@Composable
fun ArgovisumTextField(
    value: String,
    onValueChange: (String) -> Unit,
    placeholder: String,
    modifier: Modifier = Modifier,
    isPassword: Boolean = false,
    icon: @Composable (() -> Unit)? = null
) {
    var isPasswordVisible by remember { mutableStateOf(false) }

    TextField(
        value = value,
        onValueChange = onValueChange,
        modifier = modifier
            .fillMaxWidth()
            .height(56.dp),
        placeholder = {
            Text(placeholder, color = TextDarkGray, fontSize = 14.sp)
        },
        leadingIcon = icon,
        trailingIcon = if (isPassword) {
            {
                IconButton(onClick = { isPasswordVisible = !isPasswordVisible }) {
                    Icon(
                        if (isPasswordVisible) Icons.Default.Close else Icons.Default.Close,
                        contentDescription = null,
                        tint = CyanNeon
                    )
                }
            }
        } else null,
        visualTransformation = if (isPassword && !isPasswordVisible) {
            PasswordVisualTransformation()
        } else {
            VisualTransformation.None
        },
        colors = TextFieldDefaults.colors(
            focusedContainerColor = SurfaceDark,
            unfocusedContainerColor = SurfaceDark,
            focusedIndicatorColor = CyanNeon,
            unfocusedIndicatorColor = TextDarkGray.copy(alpha = 0.3f),
            cursorColor = CyanNeon,
            focusedLabelColor = CyanNeon,
            unfocusedLabelColor = TextDarkGray
        ),
        shape = RoundedCornerShape(12.dp),
        singleLine = true,
        textStyle = androidx.compose.material3.LocalTextStyle.current.copy(
            color = TextWhite,
            fontSize = 14.sp
        )
    )
}

// ========== CARD COMPONENT ==========
@Composable
fun ArgovisumCard(
    modifier: Modifier = Modifier,
    borderColor: Color = CyanNeon,
    backgroundColor: Color = SurfaceDark,
    content: @Composable () -> Unit
) {
    Card(
        modifier = modifier
            .fillMaxWidth()
            .border(1.dp, borderColor.copy(alpha = 0.5f), RoundedCornerShape(16.dp)),
        colors = CardDefaults.cardColors(containerColor = backgroundColor),
        shape = RoundedCornerShape(16.dp)
    ) {
        content()
    }
}

// ========== NEON BADGE ==========
@Composable
fun NeonBadge(
    text: String,
    backgroundColor: Color = CyanNeon,
    textColor: Color = DarkBG,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .background(backgroundColor.copy(alpha = 0.2f), RoundedCornerShape(20.dp))
            .border(1.dp, backgroundColor, RoundedCornerShape(20.dp))
            .padding(horizontal = 12.dp, vertical = 6.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = text,
            color = backgroundColor,
            fontSize = 12.sp,
            fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
        )
    }
}

// ========== THEME TOGGLE SWITCH ==========
@Composable
fun ThemeToggle(
    isDarkMode: Boolean,
    onToggle: (Boolean) -> Unit,
    modifier: Modifier = Modifier
) {
    Switch(
        checked = isDarkMode,
        onCheckedChange = onToggle,
        modifier = modifier,
        colors = SwitchDefaults.colors(
            checkedThumbColor = CyanNeon,
            checkedTrackColor = CyanNeon.copy(alpha = 0.3f),
            uncheckedThumbColor = MagentaNeon,
            uncheckedTrackColor = MagentaNeon.copy(alpha = 0.3f)
        )
    )
}

// ========== GRADIENT TEXT ==========
@Composable
fun GradientText(
    text: String,
    modifier: Modifier = Modifier,
    fontSize: androidx.compose.ui.unit.TextUnit = 24.sp,
    fontWeight: androidx.compose.ui.text.font.FontWeight = androidx.compose.ui.text.font.FontWeight.Bold
) {
    Text(
        text = text,
        modifier = modifier,
        fontSize = fontSize,
        fontWeight = fontWeight,
        color = CyanNeon,
        letterSpacing = 0.5.sp
    )
}

// ========== LOADING SHIMMER ==========
@Composable
fun ShimmerEffect(
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .background(
                color = SurfaceDark,
                shape = RoundedCornerShape(8.dp)
            )
    )
}

// ========== SECTION HEADER ==========
@Composable
fun SectionHeader(
    title: String,
    subtitle: String? = null,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth()) {
        Text(
            text = title,
            color = TextWhite,
            fontSize = 20.sp,
            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
        )
        if (subtitle != null) {
            Text(
                text = subtitle,
                color = TextGray,
                fontSize = 14.sp,
                modifier = Modifier.padding(top = 4.dp)
            )
        }
    }
}

// ========== PROGRESS INDICATOR CUSTOM ==========
@Composable
fun ArgovisumProgressBar(
    progress: Float,
    modifier: Modifier = Modifier,
    backgroundColor: Color = SurfaceDark,
    progressColor: Color = CyanNeon
) {
    Box(
        modifier = modifier
            .fillMaxWidth()
            .height(8.dp)
            .background(backgroundColor, RoundedCornerShape(4.dp))
    ) {
        Box(
            modifier = Modifier
                .fillMaxHeight()
                .fillMaxWidth(progress)
                .background(progressColor, RoundedCornerShape(4.dp))
        )
    }
}
