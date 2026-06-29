import streamlit as st
import numpy as np
from PIL import Image
import plotly.express as px
from database import log_activity

# Check deep learning status
try:
    import tensorflow as tf
    from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input, decode_predictions
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False

@st.cache_resource
def load_mobilenet_model():
    """Loads pre-trained Keras MobileNetV2 if TensorFlow is available."""
    if not HAS_TENSORFLOW:
        return None
    try:
        # Downloads ~14MB ImageNet pre-trained weights
        model = MobileNetV2(weights='imagenet')
        return model
    except Exception:
        return None

def get_dominant_colors(pil_image, num_colors=3) -> list:
    """Extracts top dominant RGB colors from an image using Scikit-Learn KMeans."""
    try:
        from sklearn.cluster import KMeans
        # Resize to speed up clustering
        img_small = pil_image.resize((60, 60))
        img_arr = np.array(img_small)
        
        # Handle transparency or grayscale
        if len(img_arr.shape) == 3:
            if img_arr.shape[2] == 4:
                img_arr = img_arr[:, :, :3]
            pixels = img_arr.reshape(-1, 3)
        else:
            pixels = np.stack([img_arr.flatten()]*3, axis=1)
            
        # Cluster pixels
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=5)
        kmeans.fit(pixels)
        
        colors = kmeans.cluster_centers_.astype(int)
        labels = kmeans.labels_
        counts = np.bincount(labels)
        percentages = counts / len(pixels)
        
        results = []
        for i in range(num_colors):
            rgb = colors[i]
            hex_color = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
            results.append({
                "hex": hex_color,
                "rgb": rgb,
                "percentage": percentages[i]
            })
        # Sort by percentage descending
        results = sorted(results, key=lambda x: x["percentage"], reverse=True)
        return results
    except Exception:
        return []

def run_classifier_module(username: str):
    """Renders the Image Classification UI."""
    st.markdown("<h2 class='gradient-subheader'>🖼️ Image Classification</h2>", unsafe_allow_html=True)
    st.write("Upload an image to predict its category and analyze its visual properties.")
    
    # Engine Mode indicator
    model = load_mobilenet_model()
    if model is not None:
        st.markdown("<span class='engine-badge dl'>Deep Learning (MobileNetV2) Enabled</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='engine-badge hybrid'>Hybrid-Local Engine (Pillow + K-Means ML)</span>", unsafe_allow_html=True)
        
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    # Image uploader
    uploaded_file = st.file_uploader("Choose an image file (PNG, JPG, JPEG):", type=["png", "jpg", "jpeg"])
    
    if uploaded_file is not None:
        # Load and show image
        try:
            image_obj = Image.open(uploaded_file)
            st.image(image_obj, caption="Uploaded Image", use_container_width=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 📋 Image Details")
                st.write(f"📁 **Format**: `{image_obj.format}`")
                st.write(f"📐 **Dimensions**: `{image_obj.size[0]} x {image_obj.size[1]}` pixels")
                st.write(f"🎨 **Color Mode**: `{image_obj.mode}`")
                
                # Predict category
                if st.button("🚀 Analyze & Predict"):
                    with st.spinner("Extracting features..."):
                        # Log activity
                        log_activity(username, "Classifier", "classify_image", f"Format: {image_obj.format}, Size: {image_obj.size}")
                        
                        if model is not None:
                            try:
                                # MobileNetV2 standard preprocess
                                img_resized = image_obj.resize((224, 224))
                                x = np.array(img_resized)
                                if x.shape[2] == 4:
                                    x = x[:, :, :3]
                                x = np.expand_dims(x, axis=0)
                                x = preprocess_input(x)
                                
                                # Predict
                                preds = model.predict(x)
                                decoded = decode_predictions(preds, top=3)[0]
                                
                                st.markdown("### 🏷️ Top Predictions (ImageNet)")
                                for rank, (imagenet_id, label, confidence) in enumerate(decoded):
                                    st.write(f"**{rank+1}. {label.replace('_', ' ').title()}**")
                                    st.progress(float(confidence))
                                    st.write(f"Confidence: `{confidence*100:.1f}%`")
                            except Exception as e:
                                st.error(f"Prediction failed: {e}")
                        else:
                            # Simulated prediction based on KMeans color analysis
                            st.markdown("### 🏷️ Predicted Tags (Simulated)")
                            st.write("_TensorFlow is not compiled on this environment. Based on color palettes and dimensions:_")
                            
                            # Heuristic analysis
                            dominant_list = get_dominant_colors(image_obj, 3)
                            if dominant_list:
                                primary_rgb = dominant_list[0]["rgb"]
                                r, g, b = primary_rgb[0], primary_rgb[1], primary_rgb[2]
                                
                                if g > r and g > b:
                                    category = "Forest / Vegetation / Nature Landscape"
                                    confidence = 0.82
                                elif b > r and b > g:
                                    category = "Sky / Ocean / Water Body"
                                    confidence = 0.79
                                elif r > g and r > b and r > 180 and g > 180 and b > 180:
                                    category = "Document / Text Page / White Background"
                                    confidence = 0.91
                                else:
                                    category = "Studio Object / Abstract Artwork"
                                    confidence = 0.65
                            else:
                                category = "General Object"
                                confidence = 0.50
                                
                            st.write(f"**1. {category}**")
                            st.progress(confidence)
                            st.write(f"Confidence: `{confidence*100:.1f}%` (Simulated)")
                            st.markdown("> To enable real 1000-class deep learning prediction, please install `tensorflow` or `torch` in your Python environment.")
                            
            with col2:
                st.markdown("### 🎨 Dominant Colors (K-Means)")
                with st.spinner("Calculating color clusters..."):
                    dominant_list = get_dominant_colors(image_obj, 3)
                    
                    if dominant_list:
                        for idx, color_info in enumerate(dominant_list):
                            hex_val = color_info["hex"]
                            pct = color_info["percentage"] * 100
                            rgb_val = color_info["rgb"]
                            
                            # Color display block
                            st.markdown(
                                f"<div style='display:flex; align-items:center; margin-bottom:12px;'>"
                                f"<div style='width:40px; height:40px; border-radius:8px; background-color:{hex_val}; border:1px solid rgba(255,255,255,0.2); margin-right:12px;'></div>"
                                f"<div>"
                                f"<b>Color {idx+1}</b>: <code style='color:{hex_val}'>{hex_val}</code><br/>"
                                f"Share: <b>{pct:.1f}%</b> | RGB: {list(rgb_val)}"
                                f"</div>"
                                f"</div>",
                                unsafe_allow_html=True
                            )
                            
                        # Plotly pie chart of color breakdown
                        df_colors = pd.DataFrame(dominant_list)
                        fig_colors = px.pie(df_colors, values="percentage", names="hex",
                                            color="hex", color_discrete_sequence=df_colors["hex"].tolist(),
                                            hole=0.3, height=180)
                        fig_colors.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                                                 paper_bgcolor="rgba(0,0,0,0)", font_color="#f3f4f6")
                        st.plotly_chart(fig_colors, use_container_width=True)
                    else:
                        st.write("Could not extract colors.")
                        
        except Exception as e:
            st.error(f"Error reading image: {e}")
            
    st.markdown("</div>", unsafe_allow_html=True)
