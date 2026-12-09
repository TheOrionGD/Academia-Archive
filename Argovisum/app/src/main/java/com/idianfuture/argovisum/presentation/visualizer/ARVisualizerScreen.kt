package com.idianfuture.argovisum.presentation.visualizer

import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*
import kotlinx.coroutines.delay

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.algorithms.AlgorithmViewModel
import com.idianfuture.argovisum.domain.models.VisualStep

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import io.github.sceneview.ar.ARScene
import io.github.sceneview.rememberEngine
import io.github.sceneview.rememberModelLoader
import io.github.sceneview.rememberMaterialLoader
import io.github.sceneview.node.CubeNode
import dev.romainguy.kotlin.math.Float3
import android.graphics.BitmapFactory
import com.google.ar.core.AugmentedImage
import com.google.ar.core.AugmentedImageDatabase
import com.google.ar.core.Config
import com.google.ar.core.TrackingState
import io.github.sceneview.ar.node.AnchorNode
import com.google.ar.core.Anchor

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ARVisualizerScreen(
    navController: NavHostController,
    algorithmId: String? = "quick_sort",
    viewModel: AlgorithmViewModel = viewModel()
) {
    LaunchedEffect(algorithmId) {
        viewModel.selectAlgorithm(algorithmId ?: "quick_sort")
    }

    val selectedAlgoState = viewModel.selectedAlgorithm.collectAsState()
    val algo = selectedAlgoState.value
    val stepsState = viewModel.simulationSteps.collectAsState()
    val steps = stepsState.value
    val currentStepState = viewModel.currentStep.collectAsState()
    val currentStep = currentStepState.value
    val isPlayingState = viewModel.isPlaying.collectAsState()
    val isPlaying = isPlayingState.value

    var showFormulas by remember { mutableStateOf(false) }
    var showTelemetry by remember { mutableStateOf(false) }

    if (steps.isEmpty()) {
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

    val name = algo?.name ?: "Loading..."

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
                        text = "Labs — $name AR",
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
                actions = {
                    Button(
                        onClick = { navController.navigate("quiz_arena/$algorithmId") },
                        colors = ButtonDefaults.buttonColors(containerColor = MagentaNeon),
                        shape = RoundedCornerShape(8.dp),
                        modifier = Modifier.padding(end = 8.dp)
                    ) {
                        Text(
                            text = "Quiz Arena",
                            color = DarkBG,
                            fontWeight = FontWeight.Bold,
                            fontSize = 12.sp
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = SurfaceDark)
            )

            // AR 3D canvas viewport
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .weight(1f)
                    .padding(16.dp)
                    .background(SurfaceDark.copy(alpha = 0.5f), RoundedCornerShape(16.dp))
                    .border(1.dp, CyanNeon.copy(alpha = 0.2f), RoundedCornerShape(16.dp))
            ) {
                // Interactive Grid
                Spatial3DGrid(
                    stepData = steps[currentStep],
                    modifier = Modifier.fillMaxSize()
                )

                // Overlay Panels (simulated AR overlay)
                if (showFormulas) {
                    Box(
                        modifier = Modifier
                            .align(Alignment.TopStart)
                            .padding(16.dp)
                            .width(220.dp)
                    ) {
                        AROverlayCard(title = "Formula Overlay") {
                            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                val worst = if (algorithmId == "bubble_sort" || algorithmId == "selection_sort") "O(n²)" else "O(n log n)"
                                FormulaRow("Worst Case", worst)
                                FormulaRow("Average Case", algo?.timeComplexityAverage ?: "O(n log n)")
                                FormulaRow("Best Case", algo?.timeComplexityBest ?: "O(n log n)")
                            }
                        }
                    }
                }

                if (showTelemetry) {
                    Box(
                        modifier = Modifier
                            .align(Alignment.TopEnd)
                            .padding(16.dp)
                            .width(220.dp)
                    ) {
                        AROverlayCard(title = "Telemetry") {
                            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                TelemetryRow("Comparisons", "${currentStep * 2 + 3}")
                                TelemetryRow("Active Pointers", "L/R marker")
                                TelemetryRow("Exec State", "Verified")
                            }
                        }
                    }
                }

                // AR UI Indicator bottom
                Text(
                    text = steps[currentStep].stateMsg,
                    color = TextWhite,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .padding(bottom = 16.dp, start = 20.dp, end = 20.dp)
                        .background(SurfaceDark, RoundedCornerShape(8.dp))
                        .border(1.dp, CyanNeon.copy(alpha = 0.4f), RoundedCornerShape(8.dp))
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                    maxLines = 2
                )
            }

            // Controllers & Navigation Shortcuts
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 24.dp, vertical = 16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                // Play/Pause/Reset Controls
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    IconButton(
                        onClick = {
                            viewModel.resetSimulation()
                        },
                        modifier = Modifier
                            .background(SurfaceDark, RoundedCornerShape(8.dp))
                            .border(1.dp, PurpleNeon, RoundedCornerShape(8.dp))
                    ) {
                        Icon(Icons.Default.Refresh, contentDescription = "Reset", tint = PurpleNeon)
                    }

                    // Toggles for overlay
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        TextButton(
                            onClick = { showFormulas = !showFormulas },
                            colors = ButtonDefaults.textButtonColors(
                                containerColor = if (showFormulas) CyanNeon.copy(alpha = 0.15f) else Color.Transparent
                            )
                        ) {
                            Text("Formula", color = if (showFormulas) CyanNeon else TextGray, fontSize = 12.sp)
                        }

                        TextButton(
                            onClick = { showTelemetry = !showTelemetry },
                            colors = ButtonDefaults.textButtonColors(
                                containerColor = if (showTelemetry) MagentaNeon.copy(alpha = 0.15f) else Color.Transparent
                            )
                        ) {
                            Text("Telemetry", color = if (showTelemetry) MagentaNeon else TextGray, fontSize = 12.sp)
                        }
                    }

                    IconButton(
                        onClick = { viewModel.togglePlayback() },
                        enabled = currentStep < steps.size - 1,
                        modifier = Modifier
                            .background(if (currentStep < steps.size - 1) CyanNeon else SurfaceDark, RoundedCornerShape(8.dp))
                    ) {
                        Icon(
                            Icons.Default.PlayArrow,
                            contentDescription = "Play",
                            tint = if (currentStep < steps.size - 1) DarkBG else TextGray
                        )
                    }
                }

                Divider(color = TextDarkGray.copy(alpha = 0.2f))

                // Navigation Shortcuts to associated tabs
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    ShortcutCard(title = "Code Tracer", modifier = Modifier.weight(1f)) {
                        navController.navigate("code_tracer/$algorithmId")
                    }
                    ShortcutCard(title = "Sandbox Mode", modifier = Modifier.weight(1f)) {
                        navController.navigate("code_sandbox/$algorithmId")
                    }
                }
            }
        }
    }
}

@Composable
private fun Spatial3DGrid(
    stepData: VisualStep,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current

    // Camera Permission request flow
    var hasCameraPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.CAMERA
            ) == PackageManager.PERMISSION_GRANTED
        )
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
        onResult = { granted ->
            hasCameraPermission = granted
        }
    )

    LaunchedEffect(Unit) {
        if (!hasCameraPermission) {
            permissionLauncher.launch(Manifest.permission.CAMERA)
        }
    }

    if (!hasCameraPermission) {
        Box(
            modifier = modifier
                .background(SurfaceDark),
            contentAlignment = Alignment.Center
        ) {
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text(
                    text = "Camera Permission Required for AR",
                    color = TextWhite,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold
                )
                Button(
                    onClick = { permissionLauncher.launch(Manifest.permission.CAMERA) },
                    colors = ButtonDefaults.buttonColors(containerColor = CyanNeon)
                ) {
                    Text("Grant Permission", color = DarkBG)
                }
            }
        }
        return
    }

    val engine = rememberEngine()
    val modelLoader = rememberModelLoader(engine)
    val materialLoader = rememberMaterialLoader(engine)

    // Create materials for element states
    val defaultMaterial = remember(materialLoader) {
        materialLoader.createColorInstance(
            color = CyanNeon,
            metallic = 0.5f,
            roughness = 0.2f,
            reflectance = 0.5f
        )
    }
    val pivotMaterial = remember(materialLoader) {
        materialLoader.createColorInstance(
            color = GoldenYellow,
            metallic = 0.8f,
            roughness = 0.1f,
            reflectance = 0.8f
        )
    }
    val activeMaterial = remember(materialLoader) {
        materialLoader.createColorInstance(
            color = MagentaNeon,
            metallic = 0.5f,
            roughness = 0.2f,
            reflectance = 0.5f
        )
    }

    // Load bitmap from assets
    val bitmap = remember(context) {
        try {
            context.assets.open("brand_logo.png").use { inputStream ->
                BitmapFactory.decodeStream(inputStream)
            }
        } catch (e: Exception) {
            null
        }
    }

    var currentAnchor by remember { mutableStateOf<Anchor?>(null) }

    // Build the list of child nodes based on current stepData
    val count = stepData.array.size
    val spacing = 0.15f
    val startX = -(count - 1) * spacing / 2.0f

    val nodes = remember(stepData, defaultMaterial, pivotMaterial, activeMaterial, currentAnchor) {
        stepData.array.mapIndexed { idx, valItem ->
            val height = (valItem.toFloat() / 22f) * 0.4f + 0.05f
            val x = startX + idx * spacing
            val z = if (currentAnchor != null) 0.0f else -1.2f
            val y = if (currentAnchor != null) height / 2f else height / 2f - 0.2f

            val material = when {
                idx == stepData.pivotIdx -> pivotMaterial
                idx == stepData.activeL || idx == stepData.activeR -> activeMaterial
                else -> defaultMaterial
            }

            CubeNode(
                engine = engine,
                size = Float3(0.08f, height, 0.08f),
                center = Float3(x, y, z),
                materialInstance = material
            )
        }
    }

    val sceneNodes = remember(currentAnchor, nodes) {
        val anchor = currentAnchor
        if (anchor != null) {
            val anchorNode = AnchorNode(engine = engine, anchor = anchor)
            nodes.forEach { anchorNode.addChildNode(it) }
            listOf(anchorNode)
        } else {
            nodes
        }
    }

    ARScene(
        modifier = modifier,
        engine = engine,
        modelLoader = modelLoader,
        sessionConfiguration = { session, config ->
            if (bitmap != null) {
                val database = AugmentedImageDatabase(session)
                database.addImage("brand_logo", bitmap)
                config.augmentedImageDatabase = database
            }
        },
        onSessionUpdated = { session, frame ->
            if (currentAnchor == null) {
                val updatedImages = frame.getUpdatedTrackables(AugmentedImage::class.java)
                for (image in updatedImages) {
                    if (image.trackingState == TrackingState.TRACKING && image.name == "brand_logo") {
                        currentAnchor = image.createAnchor(image.centerPose)
                        break
                    }
                }
            }
        },
        childNodes = sceneNodes
    )
}

@Composable
private fun AROverlayCard(
    title: String,
    content: @Composable () -> Unit
) {
    Card(
        colors = CardDefaults.cardColors(containerColor = SurfaceDark.copy(alpha = 0.9f)),
        shape = RoundedCornerShape(12.dp),
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, CyanNeon.copy(alpha = 0.3f), RoundedCornerShape(12.dp))
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(
                text = title,
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = CyanNeon
            )
            content()
        }
    }
}

@Composable
private fun FormulaRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(label, fontSize = 10.sp, color = TextGray)
        Text(value, fontSize = 10.sp, color = TextWhite, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun TelemetryRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(label, fontSize = 10.sp, color = TextGray)
        Text(value, fontSize = 10.sp, color = MagentaNeon, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun ShortcutCard(
    title: String,
    modifier: Modifier = Modifier,
    onClick: () -> Unit
) {
    Box(
        modifier = modifier
            .background(SurfaceDark, RoundedCornerShape(8.dp))
            .border(1.dp, CyanNeon.copy(alpha = 0.2f), RoundedCornerShape(8.dp))
            .clickable(onClick = onClick)
            .padding(vertical = 12.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = title,
            fontSize = 12.sp,
            color = TextWhite,
            fontWeight = FontWeight.SemiBold
        )
    }
}
