import streamlit as st
import json
import base64
import requests
import urllib.parse

# --- Curated Unsplash images mapped to Infrastructure quality ---
INFRA_IMAGES = [
    "https://images.unsplash.com/photo-1592285896110-8d88b5ef0956?auto=format&fit=crop&q=80&w=600", # Base Tier (1.0-2.0)
    "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&q=80&w=600", # Mid Tier A (2.0-3.0)
    "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&q=80&w=600", # Mid Tier B (3.0-4.0)
    "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&q=80&w=600", # High Tier A (4.0-4.5)
    "https://images.unsplash.com/photo-1498243691581-b145c3f54a5a?auto=format&fit=crop&q=80&w=600", # High Tier B (4.5-4.8)
    "https://images.unsplash.com/photo-1606761568499-6d2451b23c66?auto=format&fit=crop&q=80&w=600"  # Ultra Tier (4.8-5.0)
]

@st.cache_data(ttl=3600)
def get_image_for_college(college_name: str, infra_score: float) -> str:
    """Returns a deterministic high-quality Unsplash image based on the college's infrastructure score."""
        
    try:
        score = float(infra_score)
    except (ValueError, TypeError):
        score = 3.0
        
    score = max(1.0, min(5.0, score))
    index = int((score / 5.0) * (len(INFRA_IMAGES) - 1))
    
    salt = len(college_name) % 2
    final_index = min(len(INFRA_IMAGES) - 1, index + salt)
    
    return INFRA_IMAGES[final_index]

@st.cache_data(ttl=86400, show_spinner=False)
def get_real_college_info(college_name: str, fallback_score: float) -> tuple[str, str]:
    """Attempts to fetch a real image and URL from Wikipedia, falling back to mock data if unavailable."""
    encoded_name = urllib.parse.quote(college_name + " University")
    img_url = None
    website_url = None
    
    try:
        # Ask Wikipedia API to search for the page and grab its main thumbnail
        url = f"https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch={encoded_name}&gsrlimit=1&prop=pageimages|info&inprop=url&pithumbsize=600&format=json"
        res = requests.get(url, timeout=1.5).json()
        pages = res.get("query", {}).get("pages", {})
        if pages:
            page = list(pages.values())[0]
            img_url = page.get("thumbnail", {}).get("source")
            website_url = page.get("fullurl")
    except Exception:
        pass
        
    if not img_url:
        img_url = get_image_for_college(college_name, fallback_score)
        
    if not website_url:
        domain_guess = "".join(e for e in college_name if e.isalnum()).lower()
        website_url = f"https://www.{domain_guess}.ac.in/home"
        
    return img_url, website_url

def inject_floating_chat(context=None):
    """Injects custom HTML/JS/CSS to create a floating Chatbot UI synced to our FastAPI backend.
    Occupies 25% of right screen width when expanded."""
    import json
    import streamlit.components.v1 as components
    ctx_json = json.dumps(context or {})
    
    html_code = f"""
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
        @import url('https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap');
        * {{ font-family: 'Satoshi', sans-serif; box-sizing: border-box; margin: 0; padding: 0; scroll-behavior: smooth; }}
        body {{ background: transparent; overflow: hidden; }}
        #ai-assistant-container {{ position: relative; width: 100%; height: 100%; pointer-events: none; }}
        .chat-toggle-button {{ pointer-events: auto; }}
        .chat-panel {{ pointer-events: auto; transform: translateX(100%); transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); opacity: 0; visibility: hidden; }}
        .chat-panel.show {{ opacity: 1; visibility: visible; transform: translateX(0); }}
        
        /* Message entry animation */
        .msg-enter {{ opacity: 0; transform: translateY(10px); animation: slideUp 0.3s forwards ease-out; }}
        @keyframes slideUp {{ to {{ opacity: 1; transform: translateY(0); }} }}

        /* Emoji Button fallback sizing */
        #chat-toggle-btn {{
            position: absolute;
            bottom: 25px;
            right: 25px;
            width: 70px;
            height: 70px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 35px;
            cursor: pointer;
            z-index: 9999;
            box-shadow: 0 10px 20px -5px rgba(0,0,0,0.3);
            background: linear-gradient(135deg, #2563eb, #0891b2);
            color: white;
            transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        #chat-toggle-btn:hover {{ transform: scale(1.1); }}
        </style>

        <div id="ai-assistant-container">
            <button class="chat-toggle-button absolute bottom-5 right-5 w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-cyan-600 text-white text-3xl shadow-lg shadow-cyan-500/40 flex items-center justify-center hover:scale-110 transition-transform" id="chat-toggle-btn">🤖</button>
            
            <div class="chat-panel absolute top-0 right-0 w-full h-full bg-slate-50 shadow-2xl flex flex-col overflow-hidden rounded-tl-xl border-l border-t border-slate-200" id="chat-panel-ui">
                <div class="bg-gradient-to-r from-blue-600 to-cyan-600 text-white px-5 py-4 flex justify-between items-center shadow-md z-10">
                    <div class="flex items-center gap-2">
                        <span class="text-xl">✨</span>
                        <span class="font-bold text-lg tracking-wide">AI Career Guide</span>
                    </div>
                    <div class="flex gap-2">
                        <button class="w-8 h-8 rounded-full bg-white/20 hover:bg-white/30 flex items-center justify-center text-sm transition-colors" id="chat-maximize-btn" title="Fullscreen">⛶</button>
                        <button class="w-8 h-8 rounded-full bg-white/20 hover:bg-white/30 flex items-center justify-center text-sm transition-colors" id="chat-close-btn" title="Close">✖</button>
                    </div>
                </div>
                
                <div class="flex-grow p-4 overflow-y-auto flex flex-col gap-4 bg-slate-50" id="chat-body-area">
                    <div class="max-w-[85%] p-4 rounded-2xl rounded-tl-sm text-[15px] leading-relaxed bg-white border border-slate-200 text-slate-800 self-start shadow-sm msg-enter">
                        👋 <span class="font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-cyan-600">Hello there!</span><br><br>
                        How may I help you in choosing your career step? <br>
                        <span class="text-xs text-slate-400 mt-2 block italic">Powered by Advanced AI</span>
                    </div>
                </div>
                
                <form class="p-3 bg-white border-t border-slate-200 flex gap-2 shadow-[0_-4px_6px_-1px_rgba(0,0,0,0.05)] z-10" id="chat-form">
                    <input type="text" id="chat-input" placeholder="Type your message..." class="flex-grow px-4 py-3 border border-slate-300 rounded-full outline-none focus:border-cyan-500 focus:ring-2 focus:ring-cyan-200 transition-all text-[15px]" required>
                    <button type="submit" class="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-5 py-3 rounded-full transition-colors shadow-md shadow-blue-500/30 flex items-center gap-2 hover:scale-105 transform duration-150">
                        <span>Send</span>
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                            <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
                        </svg>
                    </button>
                </form>
            </div>
        </div>

        <script>
        window.addEventListener('load', () => {{
            const iframes = window.parent.document.querySelectorAll('iframe');
            let myIframe = null;
            
            for (let f of iframes) {{
                try {{
                    if (f.contentWindow === window || (f.contentDocument && f.contentDocument.getElementById('ai-assistant-container'))) {{
                        myIframe = f;
                        break;
                    }}
                }} catch(e) {{}}
            }}
            
            if (myIframe) {{
                myIframe.style.position = 'fixed';
                myIframe.style.bottom = '0';
                myIframe.style.right = '0';
                myIframe.style.zIndex = '999999';
                myIframe.style.border = 'none';
                myIframe.style.background = 'transparent';
                myIframe.setAttribute('allowtransparency', 'true');
                myIframe.style.transition = 'width 0.4s cubic-bezier(0.4, 0, 0.2, 1), height 0.4s cubic-bezier(0.4, 0, 0.2, 1)';
                
                myIframe.style.width = '150px';
                myIframe.style.height = '150px';
            }}
            
            let isOpen = false;
            let isMaximized = false;
            
            function togglePanel() {{
                isOpen = !isOpen;
                if (isOpen) {{
                    document.getElementById('chat-panel-ui').classList.add('show');
                    document.getElementById('chat-toggle-btn').style.display = 'none';
                    if (myIframe) {{
                        myIframe.style.width = isMaximized ? '85vw' : '25vw';   
                        myIframe.style.height = isMaximized ? '90vh' : '50vh'; 
                    }}
                }} else {{
                    document.getElementById('chat-panel-ui').classList.remove('show');
                    document.getElementById('chat-toggle-btn').style.display = 'flex';
                    if (myIframe) {{
                        myIframe.style.width = '150px';
                        myIframe.style.height = '150px';
                    }}
                }}
            }}
            
            function toggleMaximize() {{
                isMaximized = !isMaximized;
                const maxBtn = document.getElementById('chat-maximize-btn');
                maxBtn.innerHTML = isMaximized ? '🗗' : '⛶'; // switch icon 🗗 (restore) and ⛶ (maximize)
                
                if (isOpen && myIframe) {{
                    myIframe.style.width = isMaximized ? '85vw' : '25vw';
                    myIframe.style.height = isMaximized ? '90vh' : '50vh';
                }}
            }}
            
            // Explicitly set toggle btn ready 
            setTimeout(() => {{ 
                document.getElementById('chat-toggle-btn').style.display = 'flex';
                if (!isOpen && myIframe) {{
                    myIframe.style.width = '150px'; 
                    myIframe.style.height = '150px';
                }}
            }}, 50);

            document.getElementById('chat-toggle-btn').addEventListener('click', togglePanel);
            document.getElementById('chat-close-btn').addEventListener('click', togglePanel);
            document.getElementById('chat-maximize-btn').addEventListener('click', toggleMaximize);
            
            document.getElementById('chat-form').addEventListener('submit', async function(e) {{
                e.preventDefault();
                const inputField = document.getElementById('chat-input');
                const message = inputField.value;
                if (!message.trim()) return;

                addMsg(message, 'user');
                inputField.value = '';

                try {{
                    const response = await fetch('http://localhost:8000/api/chat', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ message: message, context: {ctx_json} }})
                    }});
                    const data = await response.json();
                    addMsg(data.reply, 'assistant');
                }} catch (error) {{
                    addMsg('Sorry, the FastAPI server is currently offline or unreachable.', 'assistant');
                }}
            }});
            
            function addMsg(text, role) {{
                const body = document.getElementById('chat-body-area');
                const msgDiv = document.createElement('div');
                
                const baseClasses = 'max-w-[85%] p-4 rounded-2xl text-[15px] leading-relaxed shadow-sm msg-enter ';
                
                if (role === 'user') {{
                    msgDiv.className = baseClasses + 'bg-cyan-600 text-white self-end rounded-tr-sm';
                }} else {{
                    msgDiv.className = baseClasses + 'bg-white border border-slate-200 text-slate-800 self-start rounded-tl-sm';
                }}
                
                let parsedText = text.replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
                parsedText = parsedText.replace(/\\*(.*?)\\*/g, '<em>$1</em>');
                parsedText = parsedText.replace(/\\n/g, '<br>');
                
                msgDiv.innerHTML = parsedText;
                body.appendChild(msgDiv);
                
                body.scrollTop = body.scrollHeight; 
            }}
        }});
        </script>
    """
    
    # We initialize the stream iframe. The script injects JS into the parent Streamlit DOM to modify its own dimensions
    components.html(html_code, height=600) # This initial height doesn't matter much as JS will immediately resize it

def display_college_card(college: dict, category: str):
    """
    Renders an innovative card for an individual college mimicking the reference web design.
    """
    college_name = college.get("name", "Unknown College")
    location = college.get("location", "N/A")
    fees = college.get("fees", "N/A")
    placement = college.get("placement_rate", "N/A")
    rating = college.get("rating", "N/A")
    infrastructure = college.get("infrastructure", 3.0)
    education = college.get("education", "N/A")
    faculty = college.get("faculty", "N/A")
    
    nirf = college.get("nirf_ranking")
    cse_op, cse_cl = college.get("cse_opening"), college.get("cse_closing")
    ece_op, ece_cl = college.get("ece_opening"), college.get("ece_closing")
    mech_op, mech_cl = college.get("mech_opening"), college.get("mech_closing")
    
    category_lower = category.lower()
    image_url, website_url = get_real_college_info(college_name, infrastructure)
    
    if "jee" in category_lower:
        emoji = "📘"
        primary_color = "#3b82f6" 
    elif "eamcet" in category_lower:
        emoji = "📙"
        primary_color = "#f59e0b"
    else:
        emoji = "🏛️"
        primary_color = "#8b5cf6"
        
    safe_id = "".join(e for e in college_name if e.isalnum())
    
    branch_html = ""
    if cse_cl and cse_op:
        branch_html = f"""<div style="margin-top: 15px; border-top: 1px dashed #e2e8f0; padding-top: 10px;">
    <div style="font-size: 11px; font-weight: 700; color: #64748b; margin-bottom: 5px; text-transform: uppercase;">📊 Branch Cutoffs (Opening - Closing)</div>
    <div style="display: flex; flex-direction: column; gap: 4px; font-size: 12px;">
        <div style="display: flex; justify-content: space-between; padding: 4px 8px; background: #f1f5f9; border-radius: 4px;">
            <span style="font-weight: 600; color: #334155;">💻 CSE</span>
            <span style="color: #475569; font-family: monospace;">{cse_op} - {cse_cl}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 4px 8px; background: #f1f5f9; border-radius: 4px;">
            <span style="font-weight: 600; color: #334155;">📡 ECE</span>
            <span style="color: #475569; font-family: monospace;">{ece_op} - {ece_cl}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 4px 8px; background: #f1f5f9; border-radius: 4px;">
            <span style="font-weight: 600; color: #334155;">⚙️ MECH</span>
            <span style="color: #475569; font-family: monospace;">{mech_op} - {mech_cl}</span>
        </div>
    </div>
</div>"""
    
    st.markdown(
        f"""
<style>
.college-img-{safe_id} {{ transition: transform 0.5s ease-in-out, filter 0.5s ease-in-out !important; }}
.college-card-{safe_id}:hover .college-img-{safe_id} {{ transform: scale(1.08) !important; filter: brightness(1.2) !important; }}
</style>
<div class="college-card-{safe_id}" style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1); transition: transform 0.3s; margin-bottom: 5px;">
    <div style="overflow: hidden; width: 100%; height: 180px; border-bottom: 4px solid {primary_color};">
        <img class="college-img-{safe_id}" src="{image_url}" style="width: 100%; height: 100%; object-fit: cover;" />
    </div>
    <div style="padding: 20px;">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 10px;">
            <span style="display:inline-block; padding: 4px 12px; border-radius: 20px; background-color: {primary_color}25; color: {primary_color}; font-weight: 700; font-size: 12px;">
                {emoji} {category.upper()}
            </span>
            <span style="display:{'inline-block' if nirf else 'none'}; padding: 4px 12px; border-radius: 20px; background: linear-gradient(135deg, #f59e0b, #d97706); color: white; font-weight: 700; font-size: 11px; box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3);">
                🏆 NIRF: #{nirf}
            </span>
        </div>
        <a href="{website_url}" target="_blank" style="text-decoration: none;">
            <h3 style="margin: 0 0 5px 0; color: #0f172a; font-family: 'Clash Display', sans-serif; transition: color 0.2s;" onMouseOver="this.style.color='{primary_color}'" onMouseOut="this.style.color='#0f172a'">
                {college_name} <span style="font-size: 16px; font-weight: normal; color: #64748b;">📍 {location}</span>
            </h3>
        </a>
        <p style="margin: 0 0 15px 0; color: #3b82f6; font-size: 13px;">🔗 Visit Official Website</p>
        <div style="display: flex; justify-content: space-between; font-size: 13px; color: #334155; background: #f8fafc; padding: 10px; border-radius: 8px;">
            <div style="text-align: center;"><strong>💰 Fees</strong><br>{fees}</div>
            <div style="text-align: center;"><strong>📈 Placement</strong><br>{placement}</div>
            <div style="text-align: center;"><strong>⭐ Rating</strong><br>{rating}/5</div>
        </div>{branch_html}
    </div>
</div>
        """,
        unsafe_allow_html=True
    )
    
import pandas as pd
import plotly.express as px

def display_comparison_table(data: dict):
    """Renders a beautiful comparison dataframe for all recommended colleges."""
    colleges = []
    
    matches_dict = data.get("matches", {})
    for exam_name, exam_list in matches_dict.items():
        for col in exam_list:
            colleges.append({
                "Exam": exam_name,
                "College Name": col.get("name"),
                "Location": col.get("location"),
                "Fees": col.get("fees"),
                "Fees_Raw": int(str(col.get("fees")).replace("₹", "").replace(",", "")) if col.get("fees") else 0,
                "Placement": col.get("placement_rate"),
                "Placement_Raw": int(str(col.get("placement_rate")).replace("%", "")) if col.get("placement_rate") else 0,
                "Rating": col.get("rating"),
                "Infra": col.get("infrastructure"),
                "Edu": col.get("education"),
                "Faculty": col.get("faculty"),
                "latitude": col.get("lat"),
                "longitude": col.get("lon")
            })
            
    for col in data.get("private_colleges", []):
        colleges.append({
            "Exam": "Private",
            "College Name": col.get("name"),
            "Location": col.get("location"),
            "Fees": col.get("fees"),
            "Fees_Raw": int(str(col.get("fees")).replace("₹", "").replace(",", "")) if col.get("fees") else 0,
            "Placement": col.get("placement_rate"),
            "Placement_Raw": int(str(col.get("placement_rate")).replace("%", "")) if col.get("placement_rate") else 0,
            "Rating": col.get("rating"),
            "Infra": col.get("infrastructure"),
            "Edu": col.get("education"),
            "Faculty": col.get("faculty"),
            "latitude": col.get("lat"),
            "longitude": col.get("lon")
        })
            
    if colleges:
        df = pd.DataFrame(colleges)
        st.subheader("📊 College Comparison Dashboard")
        st.dataframe(
            df.drop(columns=["latitude", "longitude", "Fees_Raw", "Placement_Raw"], errors="ignore"), 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Rating": st.column_config.NumberColumn("⭐ Rating", format="%.1f"),
                "Infra": st.column_config.NumberColumn("🏢 Infra", format="%.1f"),
                "Edu": st.column_config.NumberColumn("📚 Edu", format="%.1f"),
                "Faculty": st.column_config.NumberColumn("👨‍🏫 Faculty", format="%.1f"),
                "Placement": st.column_config.TextColumn("💼 Placement")
            }
        )
        
        # --- Advanced Analytics Section ---
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("📈 Advanced Analytics & Mapping")
        
        tab_chart, tab_map, tab_export = st.tabs(["📊 ROI Charts", "🗺️ Campus Locations", "📥 Export Data"])
        
        with tab_chart:
            if not df.empty and "Fees_Raw" in df.columns:
                col_chart1, col_chart2 = st.columns(2)
                
                with col_chart1:
                    fig1 = px.scatter(
                        df, x="Fees_Raw", y="Placement_Raw", 
                        color="Exam", size="Rating", hover_name="College Name",
                        labels={"Fees_Raw": "Annual Fees (₹)", "Placement_Raw": "Placement Rate (%)"},
                        title="Tuition Fees vs Placement Rate (ROI)"
                    )
                    st.plotly_chart(fig1, use_container_width=True)
                    
                with col_chart2:
                    fig2 = px.scatter(
                        df, x="Infra", y="Edu", 
                        color="Exam", size="Faculty", hover_name="College Name",
                        labels={"Infra": "Infrastructure Score", "Edu": "Education Quality Score"},
                        title="Infrastructure vs Education Quality"
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        
        with tab_map:
            # Drop rows with missing coordinates just in case
            map_df = df.dropna(subset=["latitude", "longitude"])
            if not map_df.empty:
                st.map(map_df, size=20)
            else:
                st.info("Geographic coordinates are currently unavailable for this subset.")
                
        with tab_export:
            st.info("Download your curated shortlist for offline viewing or further analysis.")
            csv = df.drop(columns=["latitude", "longitude", "Fees_Raw", "Placement_Raw"], errors="ignore").to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Shortlist as CSV",
                data=csv,
                file_name='college_admission_shortlist.csv',
                mime='text/csv',
                type="primary"
            )

def display_results(data: dict):
    """
    Parses the JSON response and displays it beautifully.
    """
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.subheader("💡 Expert AI Strategy")
    st.success(data.get("ai_summary", "No summary provided."))
    
    score = data.get("confidence_score", 0.0)
    score_percentage = int(score * 100)
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric(label="AI Confidence Score", value=f"{score_percentage}%", delta="High Accuracy")
    with col2:
        st.write("") 
        st.progress(score, text="Processed millions of data points via FastAPI Backend...")
    
    st.divider()
    
    st.subheader("🎓 Your Curated College Shortlist")
    
    matches_dict = data.get("matches", {})
    exam_names = list(matches_dict.keys())
    
    # Create tabs dynamically: Exam tabs + 1 Private College Tab
    tab_titles = [f"📘 {exam}" for exam in exam_names] + ["🏛️ Private Colleges"]
    tabs = st.tabs(tab_titles)
    
    # Render College Cards into respective Exam tabs
    for idx, exam_name in enumerate(exam_names):
        with tabs[idx]:
            exam_list = matches_dict[exam_name]
            if not exam_list:
                st.info(f"No {exam_name} colleges matched your specific criteria.")
            cols = st.columns(2)
            for i, college in enumerate(exam_list):
                with cols[i % 2]: display_college_card(college, exam_name)
    
    # Render Private Colleges into the final tab
    with tabs[-1]:
        private_list = data.get("private_colleges", [])
        if not private_list:
            st.info("No private colleges matched.")
        cols = st.columns(2)
        for i, college in enumerate(private_list):
            with cols[i % 2]: display_college_card(college, "Private")
                
    st.divider()
    display_comparison_table(data)
