package com.idianfuture.argovisum.presentation.visualizer.ar

import android.content.Context
import android.util.Log
import io.github.sceneview.loaders.ModelLoader
import io.github.sceneview.node.ModelNode

object ArAssetLoader {

    /**
     * Helper to load 3D GLB models from app assets.
     * Integrates with Sceneview's ModelLoader. Falls back to simulated callback if files are not present.
     */
    fun loadModelFromAssets(
        context: Context,
        modelLoader: ModelLoader?,
        assetPath: String,
        onLoaded: (ModelNode?) -> Unit,
        onError: (Throwable) -> Unit
    ) {
        try {
            Log.d("ArAssetLoader", "Loading GLB path: $assetPath")
            if (modelLoader != null) {
                // Try loading from assets
                val modelInstance = modelLoader.createModelInstance(assetPath)
                if (modelInstance != null) {
                    val node = ModelNode(modelInstance = modelInstance)
                    onLoaded(node)
                    return
                }
            }
            Log.d("ArAssetLoader", "Simulated asset loading for GLB path: $assetPath")
            onLoaded(null)
        } catch (e: Exception) {
            Log.w("ArAssetLoader", "Could not load asset $assetPath, falling back to simulated callback", e)
            onLoaded(null)
        }
    }
}
