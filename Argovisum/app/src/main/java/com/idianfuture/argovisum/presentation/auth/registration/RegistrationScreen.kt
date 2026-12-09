package com.idianfuture.argovisum.presentation.auth.registration

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Person
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CheckboxDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.auth.AuthViewModel
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumTextField
import com.idianfuture.argovisum.ui.theme.*

@Composable
fun RegistrationScreen(
    navController: NavHostController,
    viewModel: AuthViewModel = hiltViewModel()
) {
    var fullName by remember { mutableStateOf("") }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var confirmPassword by remember { mutableStateOf("") }
    var agreeToTerms by remember { mutableStateOf(false) }
    val isLoading by viewModel.isLoading.collectAsState()
    val authError by viewModel.authError.collectAsState()
    var passwordError by remember { mutableStateOf("") }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Spacer(modifier = Modifier.height(40.dp))

            // Logo
            Text(
                text = "Argovisum",
                fontSize = 32.sp,
                fontWeight = FontWeight.Bold,
                color = CyanNeon,
                letterSpacing = 1.5.sp
            )

            Text(
                text = "Create your account",
                fontSize = 14.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )

            Spacer(modifier = Modifier.height(40.dp))

            // Full Name
            Text(
                text = "Full Name",
                fontSize = 14.sp,
                color = TextGray,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .align(Alignment.Start)
                    .padding(start = 4.dp)
            )

            ArgovisumTextField(
                value = fullName,
                onValueChange = { fullName = it },
                placeholder = "Enter your full name",
                icon = {
                    Icon(
                        Icons.Default.Person,
                        contentDescription = null,
                        tint = CyanNeon,
                        modifier = Modifier.size(20.dp)
                    )
                }
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Email
            Text(
                text = "University Email",
                fontSize = 14.sp,
                color = TextGray,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .align(Alignment.Start)
                    .padding(start = 4.dp)
            )

            ArgovisumTextField(
                value = email,
                onValueChange = { email = it },
                placeholder = "university@example.com",
                icon = {
                    Icon(
                        Icons.Default.Email,
                        contentDescription = null,
                        tint = CyanNeon,
                        modifier = Modifier.size(20.dp)
                    )
                }
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Password
            Text(
                text = "Password",
                fontSize = 14.sp,
                color = TextGray,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .align(Alignment.Start)
                    .padding(start = 4.dp)
            )

            ArgovisumTextField(
                value = password,
                onValueChange = { password = it },
                placeholder = "Create a strong password",
                isPassword = true,
                icon = {
                    Icon(
                        Icons.Default.Lock,
                        contentDescription = null,
                        tint = CyanNeon,
                        modifier = Modifier.size(20.dp)
                    )
                }
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Confirm Password
            Text(
                text = "Confirm Password",
                fontSize = 14.sp,
                color = TextGray,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .align(Alignment.Start)
                    .padding(start = 4.dp)
            )

            ArgovisumTextField(
                value = confirmPassword,
                onValueChange = {
                    confirmPassword = it
                    passwordError = if (password != it) "Passwords do not match" else ""
                },
                placeholder = "Confirm your password",
                isPassword = true,
                icon = {
                    Icon(
                        Icons.Default.Lock,
                        contentDescription = null,
                        tint = CyanNeon,
                        modifier = Modifier.size(20.dp)
                    )
                }
            )

            if (passwordError.isNotEmpty()) {
                Text(
                    text = passwordError,
                    fontSize = 12.sp,
                    color = ErrorRed,
                    modifier = Modifier.align(Alignment.Start)
                )
            }

            Spacer(modifier = Modifier.height(20.dp))

            // Terms and Conditions
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { agreeToTerms = !agreeToTerms }
                    .padding(8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Start
            ) {
                Checkbox(
                    checked = agreeToTerms,
                    onCheckedChange = { agreeToTerms = it },
                    colors = CheckboxDefaults.colors(
                        checkedColor = CyanNeon,
                        uncheckedColor = TextDarkGray
                    )
                )

                Spacer(modifier = Modifier.width(8.dp))

                Row {
                    Text(
                        text = "I agree to the ",
                        fontSize = 12.sp,
                        color = TextGray
                    )
                    Text(
                        text = "Terms & Conditions",
                        fontSize = 12.sp,
                        color = CyanNeon,
                        textDecoration = TextDecoration.Underline,
                        modifier = Modifier.clickable { }
                    )
                }
            }

            Spacer(modifier = Modifier.height(24.dp))

            // Error Display
            authError?.let { error ->
                Text(
                    text = error,
                    fontSize = 12.sp,
                    color = ErrorRed,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier.padding(vertical = 4.dp)
                )
            }

            // Register Button
            ArgovisumButton(
                text = "Create Account",
                onClick = {
                    if (fullName.isNotEmpty() && email.isNotEmpty() && 
                        password.isNotEmpty() && password == confirmPassword && 
                        agreeToTerms) {
                        viewModel.register(fullName, email, password) {
                            navController.navigate(Route.Onboarding.route) {
                                popUpTo(Route.Registration.route) { inclusive = true }
                            }
                        }
                    }
                },
                isLoading = isLoading,
                enabled = fullName.isNotEmpty() && email.isNotEmpty() && 
                         password.isNotEmpty() && password == confirmPassword && 
                         agreeToTerms && passwordError.isEmpty()
            )

            Spacer(modifier = Modifier.height(20.dp))

            // Login Link
            Row(
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Already have an account? ",
                    fontSize = 12.sp,
                    color = TextGray
                )
                Text(
                    text = "Login here",
                    fontSize = 12.sp,
                    color = CyanNeon,
                    fontWeight = FontWeight.Bold,
                    textDecoration = TextDecoration.Underline,
                    modifier = Modifier
                        .clickable {
                            navController.popBackStack()
                        }
                        .padding(4.dp)
                )
            }

            Spacer(modifier = Modifier.height(40.dp))
        }
    }
}
