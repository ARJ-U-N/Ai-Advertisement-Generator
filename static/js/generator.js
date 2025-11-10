// ========================================
// GENERATOR PAGE LOGIC - UPDATED FOR NEW FIELDS
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('generatorForm');
    const fileUpload = document.getElementById('fileUploadArea');
    const fileInput = document.getElementById('reference_image');
    const colorInput = document.getElementById('primary_color');
    const colorDisplay = document.getElementById('color_display');
    
    // ========================================
    // FORM SUBMISSION
    // ========================================
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Collect form data - UPDATED FIELDS
            const formData = {
                shop_name: document.getElementById('shop_name')?.value || '',
                description: document.getElementById('description')?.value || '',
                specialties: document.getElementById('specialties')?.value || '',
                slogan: document.getElementById('slogan')?.value || '',
                target_audience: document.getElementById('target_audience')?.value || '',
                primary_color: document.getElementById('primary_color')?.value || '#4353EC',
                output_type: document.getElementById('output_type')?.value || 'text'
            };
            
            // Validate required fields
            if (!formData.shop_name.trim()) {
                alert('❌ Please enter your shop name');
                document.getElementById('shop_name').focus();
                return;
            }
            
            if (!formData.description.trim()) {
                alert('❌ Please describe what your business does');
                document.getElementById('description').focus();
                return;
            }
            
            // Show loading state
            const submitBtn = document.getElementById('generateBtn');
            const btnText = submitBtn.querySelector('.btn-text');
            const btnLoader = submitBtn.querySelector('.btn-loader');
            
            submitBtn.disabled = true;
            btnText.style.display = 'none';
            btnLoader.style.display = 'flex';
            
            try {
                console.log('📤 Sending data:', formData);
                
                // Call API
                const response = await fetch('/api/generate', {
                    method: 'POST',
                    headers: { 
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });
                
                const result = await response.json();
                
                if (response.ok && result.success) {
                    console.log('✅ Generation successful:', result);
                    
                    // Success! Redirect to output page
                    window.location.href = `/output/${result.asset_id}`;
                } else {
                    // Error from server
                    console.error('❌ Server error:', result);
                    alert('Error: ' + (result.error || 'Failed to generate content'));
                }
                
            } catch (error) {
                console.error('❌ Request failed:', error);
                alert('Error: Unable to connect to server. Please try again.');
            } finally {
                // Reset button state
                submitBtn.disabled = false;
                btnText.style.display = 'inline';
                btnLoader.style.display = 'none';
            }
        });
    }
    
    // ========================================
    // FILE UPLOAD HANDLING
    // ========================================
    if (fileUpload && fileInput) {
        // Click to browse
        fileUpload.addEventListener('click', () => {
            fileInput.click();
        });
        
        // File selected
        fileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                // Validate file type
                const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/svg+xml'];
                if (!validTypes.includes(file.type)) {
                    alert('Please upload a PNG, JPG, or SVG image');
                    fileInput.value = '';
                    return;
                }
                
                // Validate file size (10MB)
                const maxSize = 10 * 1024 * 1024; // 10MB in bytes
                if (file.size > maxSize) {
                    alert('File size must be less than 10MB');
                    fileInput.value = '';
                    return;
                }
                
                // Update UI
                const fileName = file.name;
                const para = fileUpload.querySelector('p');
                if (para) {
                    para.innerHTML = `<span style="color: #10b981;">✓ Selected: ${fileName}</span>`;
                }
                
                console.log('📎 File selected:', fileName, `(${(file.size / 1024).toFixed(2)} KB)`);
            }
        });
        
        // Drag and drop
        fileUpload.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileUpload.style.borderColor = '#4353FF';
            fileUpload.style.background = 'rgba(67, 83, 255, 0.05)';
        });
        
        fileUpload.addEventListener('dragleave', (e) => {
            e.preventDefault();
            fileUpload.style.borderColor = '';
            fileUpload.style.background = '';
        });
        
        fileUpload.addEventListener('drop', (e) => {
            e.preventDefault();
            fileUpload.style.borderColor = '';
            fileUpload.style.background = '';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                fileInput.dispatchEvent(new Event('change'));
            }
        });
    }
    
    // ========================================
    // COLOR PICKER SYNC
    // ========================================
    if (colorInput && colorDisplay) {
        colorInput.addEventListener('input', (e) => {
            const color = e.target.value.toUpperCase();
            colorDisplay.value = color;
            console.log('🎨 Color selected:', color);
        });
        
        // Allow manual color input
        colorDisplay.addEventListener('input', (e) => {
            let color = e.target.value.toUpperCase();
            
            // Auto-add # if missing
            if (!color.startsWith('#')) {
                color = '#' + color;
            }
            
            // Validate hex color
            if (/^#[0-9A-F]{6}$/i.test(color)) {
                colorInput.value = color;
                colorDisplay.value = color;
            }
        });
    }
    
    // ========================================
    // TAB SWITCHING (OUTPUT TYPE)
    // ========================================
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Remove active from all
            tabBtns.forEach(b => b.classList.remove('active'));
            
            // Add active to clicked
            btn.classList.add('active');
            
            // Update hidden input
            const outputType = btn.getAttribute('data-value');
            const hiddenInput = document.getElementById('output_type');
            if (hiddenInput) {
                hiddenInput.value = outputType;
            }
            
            console.log('📋 Output type:', outputType);
        });
    });
    
    // ========================================
    // CHARACTER COUNTERS (OPTIONAL)
    // ========================================
    const descriptionField = document.getElementById('description');
    const specialtiesField = document.getElementById('specialties');
    
    function updateCharCount(field, maxChars = 200) {
        if (!field) return;
        
        field.addEventListener('input', () => {
            const length = field.value.length;
            const remaining = maxChars - length;
            
            // You could add a counter display here if needed
            if (remaining < 0) {
                field.value = field.value.substring(0, maxChars);
            }
        });
    }
    
    // Enable counters if needed (currently unlimited)
    // updateCharCount(descriptionField, 500);
    // updateCharCount(specialtiesField, 300);
    
    console.log('✅ Generator page initialized');
});
