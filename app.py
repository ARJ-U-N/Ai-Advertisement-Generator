from flask import Flask, render_template, request, jsonify, redirect, url_for
from transformers import GPT2LMHeadModel, GPT2Tokenizer
import replicate
import requests
import torch
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production-2024'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# Configure Replicate
REPLICATE_API_TOKEN = os.getenv('REPLICATE_API_TOKEN')
if REPLICATE_API_TOKEN:
    os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN
    print("✅ Replicate API configured")
    print(f"🔑 Token starts with: {REPLICATE_API_TOKEN[:10]}...")
else:
    print("❌ ERROR: REPLICATE_API_TOKEN not found in .env")
    print("📝 Create a .env file with: REPLICATE_API_TOKEN=your_token_here")

# Create directories
os.makedirs('static/generated', exist_ok=True)
print(f"📁 Generated images folder: {os.path.abspath('static/generated')}")

# ========================================
# DEBUG: CHECK STATIC FILES
# ========================================
print("\n" + "="*60)
print("🔍 CHECKING STATIC FILES...")
print("="*60)
print(f"Current directory: {os.getcwd()}")
print(f"Static folder: {os.path.join(os.getcwd(), 'static')}")
print(f"CSS exists: {os.path.exists('static/css/style.css')}")
print(f"JS exists: {os.path.exists('static/js/generator.js')}")
if os.path.exists('static/css/style.css'):
    size = os.path.getsize('static/css/style.css')
    print(f"CSS file size: {size:,} bytes")
if os.path.exists('static/js/generator.js'):
    size = os.path.getsize('static/js/generator.js')
    print(f"JS file size: {size:,} bytes")
print("="*60 + "\n")

# Model configuration
model = None
tokenizer = None
device = None
model_loaded = False

# In-memory storage
brand_kits = []
asset_history = []
user_data = {
    'name': 'Alex Drake',
    'email': 'alex.drake@brandai.com',
    'company': '',
    'plan': 'Free'
}

# ========================================
# MODEL LOADING
# ========================================
def load_model():
    """Load your trained GPT-2 model"""
    global model, tokenizer, device, model_loaded
    
    try:
        print("="*60)
        print("🤖 Loading AI Model...")
        print("="*60)
        
        model_path = "./ad_text_model"
        
        if not os.path.exists(model_path):
            print(f"⚠️ Model folder not found at: {model_path}")
            print("✅ App will use smart template generation")
            model_loaded = False
            return
        
        tokenizer = GPT2Tokenizer.from_pretrained(model_path)
        tokenizer.pad_token = tokenizer.eos_token
        
        model = GPT2LMHeadModel.from_pretrained(model_path)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model.to(device)
        model.eval()
        
        model_loaded = True
        print(f"✅ Model loaded successfully on {device}!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"⚠️ Error loading model: {str(e)}")
        print("✅ App will use smart template generation")
        model_loaded = False

# ========================================
# TEXT GENERATION
# ========================================
def generate_with_ai(shop_name, description, specialties):
    """Generate using AI model"""
    if not model_loaded:
        return None
    
    try:
        prompt = f"""Shop Name: {shop_name}
Description: {description}
Specialties: {specialties}
Ad Copy:"""
        
        inputs = tokenizer.encode(prompt, return_tensors="pt").to(device)
        
        with torch.no_grad():
            outputs = model.generate(
                inputs,
                max_length=250,
                min_length=50,
                temperature=0.7,
                top_k=40,
                top_p=0.9,
                do_sample=True,
                repetition_penalty=1.5,
                pad_token_id=tokenizer.eos_token_id,
                no_repeat_ngram_size=4,
                early_stopping=True
            )
        
        result = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        if "Ad Copy:" in result:
            ad_copy = result.split("Ad Copy:")[1].strip()
            ad_copy = ad_copy.split("Shop Name:")[0].strip()
            ad_copy = ad_copy.split("\n\n")[0].strip()
            
            word_count = len(ad_copy.split())
            if 30 <= word_count <= 200 and len(ad_copy) > 100:
                return ad_copy
        
        return None
        
    except Exception as e:
        print(f"⚠️ AI generation error: {str(e)}")
        return None

def detect_industry(description, specialties):
    """Smart industry detection"""
    text = (description + " " + specialties).lower()
    
    industries = {
        "technology": ["tech", "computer", "smartphone", "laptop", "gadget", "electronics"],
        "coffee shop": ["coffee", "cafe", "espresso", "latte", "brew", "barista", "drink"],
        "fitness": ["gym", "fitness", "workout", "training", "exercise", "yoga", "cardio"],
        "restaurant": ["restaurant", "food", "cuisine", "dining", "menu"],
        "beauty": ["beauty", "cosmetics", "makeup", "skincare", "salon", "hair"],
        "retail": ["store", "shop", "boutique", "clothing", "fashion"],
        "pet": ["pet", "dog", "cat", "animal", "grooming"],
        "automotive": ["car", "auto", "vehicle", "repair", "mechanic"],
        "education": ["tutoring", "learning", "education", "teaching"],
        "healthcare": ["health", "medical", "therapy", "clinic", "wellness"]
    }
    
    for industry, keywords in industries.items():
        if any(keyword in text for keyword in keywords):
            return industry
    
    return "general business"

def generate_with_template(shop_name, description, specialties):
    """Smart template generation"""
    
    industry = detect_industry(description, specialties)
    specialty_list = [s.strip() for s in specialties.split(',')]
    specialty_text = ", ".join(specialty_list[:3])
    
    templates = {
        "technology": f"{shop_name}: Your tech upgrade starts here. {description}. {specialty_text}. Expert advice meets competitive pricing. Innovation you can trust. Visit us today.",
        
        "coffee shop": f"Fuel your day at {shop_name}. {description}. {specialty_text}. Every cup crafted with passion. Perfect for work, study, or friends. Your neighborhood coffee sanctuary awaits.",
        
        "fitness": f"Transform your body at {shop_name}. {description}. {specialty_text}. Expert trainers. Dynamic classes. Results-driven programs. More than a gym—a community of champions. Your fitness journey starts now.",
        
        "restaurant": f"Experience {shop_name}. {description}. {specialty_text}. Fresh ingredients. Authentic flavors. Every dish crafted to perfection. Taste the difference today.",
        
        "beauty": f"Radiate confidence with {shop_name}. {description}. {specialty_text}. Expert stylists. Premium products. Transform your look today.",
        
        "retail": f"Discover {shop_name}. {description}. {specialty_text}. Quality meets affordability. Shop where style comes to life.",
        
        "pet": f"Your pets deserve {shop_name}. {description}. {specialty_text}. Premium care. Because they're family.",
        
        "automotive": f"Keep moving with {shop_name}. {description}. {specialty_text}. Expert service. Honest pricing. Drive with confidence.",
        
        "education": f"Success starts at {shop_name}. {description}. {specialty_text}. Expert instruction. Proven results. Invest in your future today.",
        
        "healthcare": f"Your health matters at {shop_name}. {description}. {specialty_text}. Professional care. Trusted expertise. Wellness starts here."
    }
    
    return templates.get(industry, 
        f"Welcome to {shop_name}. {description}. {specialty_text}. Quality service meets exceptional value. Experience the difference today.")

def generate_ad(shop_name, description, specialties):
    """Main generation function"""
    shop_name = shop_name.strip()
    description = description.strip()
    specialties = specialties.strip()
    
    if not description:
        description = "We provide quality products and services"
    if not specialties:
        specialties = "Excellent service, competitive prices"
    
    if model_loaded:
        print(f"🤖 Generating with AI: {shop_name}")
        ai_result = generate_with_ai(shop_name, description, specialties)
        if ai_result:
            print("✅ AI generation successful!")
            return ai_result
        else:
            print("⚠️ AI failed, using smart template")
    
    print(f"📝 Using smart template: {shop_name}")
    return generate_with_template(shop_name, description, specialties)

# ========================================
# IMAGE GENERATION WITH FULL DEBUGGING
# ========================================
def generate_brand_image(shop_name, description, specialties, target_audience="all customers"):
    """Generate cartoon-style brand image using Replicate FLUX"""
    
    print(f"\n{'='*60}")
    print(f"🎨 IMAGE GENERATION DEBUG")
    print(f"{'='*60}")
    
    if not REPLICATE_API_TOKEN:
        print("❌ ERROR: Replicate API not configured")
        print("📝 Set REPLICATE_API_TOKEN in .env file")
        return None
    
    try:
        # Build prompt
        base_prompt = f"""Cartoon illustration of {shop_name}. {description}. Key features: {specialties}. For {target_audience}."""
        style_prompt = """ STYLE: Colorful minimal cartoon illustration, flat design, bright vibrant cheerful colors, vector art aesthetic, friendly and approachable, professional commercial quality, clean simple composition, no text or words, suitable for business branding"""
        full_prompt = base_prompt + style_prompt
        
        print(f"📝 Shop Name: {shop_name}")
        print(f"📝 Base Prompt: {base_prompt[:100]}...")
        print(f"🎨 Full Prompt Length: {len(full_prompt)} chars")
        print(f"\n🚀 Calling Replicate API...")
        
        # Call Replicate
        output = replicate.run(
            "black-forest-labs/flux-schnell",
            input={
                "prompt": full_prompt,
                "num_outputs": 1,
                "aspect_ratio": "1:1",
                "output_format": "png",
                "output_quality": 90
            }
        )
        
        print(f"✅ Replicate API responded!")
        print(f"📦 Output type: {type(output)}")
        print(f"📦 Output content: {output}")
        
        if not output or len(output) == 0:
            print("❌ ERROR: Replicate returned empty output")
            return None
        
        # Get image URL
        image_url = output[0]
        print(f"🔗 Image URL: {image_url}")
        
        # Download image
        print(f"⬇️ Downloading image...")
        response = requests.get(image_url, timeout=30)
        print(f"📡 HTTP Status: {response.status_code}")
        print(f"📊 Content Length: {len(response.content)} bytes")
        
        if response.status_code == 200:
            # Save image
            filename = f"{shop_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = os.path.join('static', 'generated', filename)
            
            print(f"💾 Saving to: {filepath}")
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            # Verify file saved
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                print(f"✅ File saved successfully! Size: {file_size:,} bytes")
            else:
                print(f"❌ ERROR: File not found after saving!")
                return None
            
            # Return web path
            web_path = f"/static/generated/{filename}"
            print(f"🌐 Web path: {web_path}")
            print(f"{'='*60}\n")
            return web_path
        else:
            print(f"❌ ERROR: Failed to download image (HTTP {response.status_code})")
            return None
        
    except Exception as e:
        print(f"❌ IMAGE GENERATION ERROR:")
        print(f"   Type: {type(e).__name__}")
        print(f"   Message: {str(e)}")
        import traceback
        print(f"\n📋 Full Traceback:")
        traceback.print_exc()
        print(f"{'='*60}\n")
        return None

# ========================================
# ROUTES
# ========================================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    stats = {
        'total_kits': len(brand_kits) or 3,
        'total_assets': len(asset_history),
        'recent_activity': asset_history[-4:] if asset_history else []
    }
    return render_template('dashboard.html', user=user_data, stats=stats)

@app.route('/brand-kits')
def brand_kits_page():
    return render_template('brand_kits.html', kits=brand_kits)

@app.route('/history')
def history():
    return render_template('history.html', assets=asset_history)

@app.route('/settings')
def settings():
    return render_template('settings.html', user=user_data)

@app.route('/upgrade')
def upgrade():
    return render_template('upgrade.html')

@app.route('/output/<int:asset_id>')
def output(asset_id):
    print(f"\n🔍 Output page requested for asset_id: {asset_id}")
    if asset_id < len(asset_history):
        asset = asset_history[asset_id]
        print(f"✅ Asset found: {asset.get('shop_name')}")
        print(f"📸 Image URL: {asset.get('image_url')}")
        return render_template('output.html', asset=asset)
    print(f"❌ Asset {asset_id} not found")
    return redirect(url_for('dashboard'))

# ========================================
# API ENDPOINTS
# ========================================
@app.route('/api/generate', methods=['POST'])
def api_generate():
    """Generate ad text AND image"""
    try:
        data = request.json
        
        shop_name = data.get('shop_name', '').strip()
        description = data.get('description', '').strip()
        specialties = data.get('specialties', '').strip()
        slogan = data.get('slogan', '').strip()
        target_audience = data.get('target_audience', '').strip()
        
        print(f"\n{'='*60}")
        print(f"📥 API REQUEST RECEIVED")
        print(f"{'='*60}")
        print(f"Shop Name: {shop_name}")
        print(f"Description: {description}")
        print(f"Specialties: {specialties}")
        print(f"Target Audience: {target_audience}")
        print(f"{'='*60}")
        
        if not shop_name:
            return jsonify({'error': 'Shop name is required'}), 400
        
        if not description:
            return jsonify({'error': 'Description is required'}), 400
        
        if not specialties:
            specialties = "Quality service, competitive prices"
        if not target_audience:
            target_audience = "all customers"
        
        # Generate text ad
        print(f"\n📝 Generating text ad...")
        ad_text = generate_ad(shop_name, description, specialties)
        print(f"✅ Text generated: {len(ad_text)} chars")
        
        # Generate image
        print(f"\n🎨 Starting image generation...")
        image_url = generate_brand_image(shop_name, description, specialties, target_audience)
        
        if image_url:
            print(f"✅ Image generation SUCCESS: {image_url}")
        else:
            print(f"⚠️ Image generation FAILED - continuing without image")
        
        # Detect industry
        industry = detect_industry(description, specialties).title()
        
        # Save to history
        asset = {
            'id': len(asset_history),
            'shop_name': shop_name,
            'industry': industry,
            'description': description,
            'specialties': specialties,
            'slogan': slogan or f"Excellence in {industry}",
            'target_audience': target_audience,
            'ad_text': ad_text,
            'image_url': image_url,
            'created_at': datetime.now().strftime('%b %d, %Y'),
            'type': 'Brand Kit',
            'model_used': 'AI' if model_loaded else 'Smart Template'
        }
        asset_history.append(asset)
        
        print(f"\n✅ Asset saved with ID: {asset['id']}")
        print(f"📊 Total assets: {len(asset_history)}")
        print(f"{'='*60}\n")
        
        return jsonify({
            'success': True,
            'ad_text': ad_text,
            'image_url': image_url,
            'asset_id': asset['id'],
            'industry': industry,
            'model_used': asset['model_used']
        })
        
    except Exception as e:
        print(f"\n❌ API ERROR:")
        print(f"   {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-brand-kit', methods=['POST'])
def save_brand_kit():
    try:
        data = request.json
        kit = {
            'id': len(brand_kits),
            'name': data.get('name'),
            'colors': data.get('colors', []),
            'created_at': datetime.now().strftime('%b %d, %Y')
        }
        brand_kits.append(kit)
        return jsonify({'success': True, 'kit_id': kit['id']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update-settings', methods=['POST'])
def update_settings():
    try:
        data = request.json
        user_data.update(data)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    return jsonify({
        'status': 'running',
        'ai_model_loaded': model_loaded,
        'replicate_configured': REPLICATE_API_TOKEN is not None,
        'device': device if model_loaded else 'N/A',
        'assets_generated': len(asset_history),
        'static_folder_exists': os.path.exists('static/generated')
    })

# ========================================
# STARTUP
# ========================================
load_model()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 BrandGenius AI Server")
    print("="*60)
    print(f"AI Model: {'✅ Loaded' if model_loaded else '📝 Template Mode'}")
    print(f"Replicate: {'✅ Configured' if REPLICATE_API_TOKEN else '❌ Not configured'}")
    print(f"Server: http://127.0.0.1:5000")
    print(f"Health: http://127.0.0.1:5000/health")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')
