"""
News Orchestrator - AI-Powered Event Timeline Generator
Streamlit Application with Groq (FREE API)

Author: [Your Name]
Date: November 2025
"""

import streamlit as st
from groq import Groq
import json
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

# ==================== PAGE CONFIGURATION ====================
st.set_page_config(
    page_title="News Orchestrator - AI Timeline Generator",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
/* ===== APP BACKGROUND ===== */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(to bottom right, #F0F4FF, #FFFFFF);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(to bottom, #DDE6FF, #EEF2FF);
    padding: 1rem;
}

/* ===== MAIN HEADER ===== */
.main-header {
    font-size: 3rem !important;
    font-weight: 900;
    color: #1E40AF;
    text-align: center;
    margin: 1rem 0 0.5rem 0;
    line-height: 1.2;
    text-shadow: 2px 2px 5px rgba(0,0,0,0.05);
}

/* ===== SUB HEADER ===== */
.sub-header {
    text-align: center;
    color: #4B5563;
    margin-bottom: 2rem;
    font-size: 1.3rem;
}

/* ===== TIMELINE CARD ===== */
.timeline-item {
    border-left: 4px solid #3B82F6;
    padding: 1rem;
    margin-bottom: 1rem;
    background-color: #F8FAFC;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    transition: transform 0.2s;
}
.timeline-item:hover {
    transform: translateY(-3px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.timeline-date {
    color: #2563EB;
    font-weight: 600;
    font-size: 0.95rem;
}

.timeline-milestone {
    font-weight: 700;
    font-size: 1.15rem;
    color: #1F2937;
    margin-top: 0.3rem;
}

.timeline-details {
    color: #4B5563;
    margin-top: 0.5rem;
    font-size: 0.95rem;
}

/* ===== SOURCE BADGES ===== */
.source-badge {
    display: inline-block;
    padding: 0.25rem 0.6rem;
    background-color: #DBEAFE;
    color: #1E3A8A;
    border-radius: 6px;
    font-size: 0.85rem;
    margin-right: 0.3rem;
    margin-top: 0.3rem;
}

/* ===== BUTTONS ===== */
.stButton>button {
    width: 100%;
    border-radius: 12px;
    font-weight: 700;
    background: linear-gradient(to right, #2563EB, #3B82F6);
    color: white;
    border: none;
    transition: background 0.3s, transform 0.2s;
}
.stButton>button:hover {
    background: linear-gradient(to right, #1D4ED8, #2563EB);
    transform: translateY(-2px);
}

/* ===== HIDE STREAMLIT DEFAULT MENU ===== */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ==================== SESSION STATE ====================
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""

# ==================== CORE FUNCTIONS ====================

@st.cache_data(ttl=3600)
def search_news(query, num_results=8):
    """Search for news articles using Google News RSS"""
    search_url = f"https://news.google.com/rss/search?q={quote(query)}&hl=en-US&gl=US&ceid=US:en"
    
    try:
        response = requests.get(search_url, timeout=10)
        soup = BeautifulSoup(response.content, 'xml')
        
        articles = []
        items = soup.find_all('item')[:num_results]
        
        for item in items:
            article = {
                'title': item.title.text if item.title else 'No Title',
                'source': item.source.text if item.source else 'Unknown Source',
                'published': item.pubDate.text if item.pubDate else 'Unknown Date',
                'url': item.link.text if item.link else '',
                'clean': (item.description.text if item.description else '')[:500]
            }
            articles.append(article)
        
        return articles
        
    except Exception as e:
        st.error(f"Error fetching news: {e}")
        return []


def analyze_event_with_groq(topic, articles, api_key):
    """Analyze news articles using Groq's Llama model"""
    
    client = Groq(api_key=api_key)
    
    # Create text blob
    text_blob = "\n\n".join(
        f"[{a['source']}] {a['published']} — {a['title']} — {a['clean']}"
        for a in articles
    )
    
    prompt = f"""
You are a news analysis AI. Analyze these articles about "{topic}" and return ONLY valid JSON.

ARTICLES:
{text_blob}

Return this EXACT JSON structure (no markdown, no preamble):
{{
  "eventTitle": "clear concise event name",
  "summary": "2-3 sentence comprehensive overview",
  "timeline": [
    {{
      "date": "YYYY-MM-DD",
      "milestone": "brief milestone",
      "details": "detailed context",
      "sources": ["source1", "source2"]
    }}
  ],
  "keyHighlights": ["fact1", "fact2", "fact3"],
  "sources": [
    {{
      "name": "Source Name",
      "credibility": "high or medium or low",
      "url": "url"
    }}
  ],
  "consistencyScore": 85,
  "discrepancies": ["any conflicts"],
  "entities": {{
    "people": ["person1"],
    "organizations": ["org1"],
    "locations": ["location1"]
  }}
}}

Extract 5-8 timeline events with YYYY-MM-DD dates. Calculate consistency 0-100.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=4096
        )
        
        output = response.choices[0].message.content
        output = output.replace("```json", "").replace("```", "").strip()
        
        result = json.loads(output)
        return result
        
    except Exception as e:
        raise Exception(f"Analysis failed: {str(e)}")


def create_timeline_visualization(timeline_data):
    """Create interactive timeline using Plotly"""
    if not timeline_data:
        return None
    
    dates = []
    milestones = []
    details = []
    
    for event in timeline_data:
        try:
            date_obj = datetime.strptime(event['date'], '%Y-%m-%d')
            dates.append(date_obj)
            milestones.append(event['milestone'][:50])
            details.append(f"{event['date']}: {event['milestone']}<br>{event['details'][:100]}...")
        except:
            continue
    
    if not dates:
        return None
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=[1] * len(dates),
        mode='markers+text',
        marker=dict(size=15, color='#3B82F6', line=dict(width=2, color='white')),
        text=milestones,
        textposition="top center",
        textfont=dict(size=10),
        hovertext=details,
        hoverinfo='text',
        showlegend=False
    ))
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=[1] * len(dates),
        mode='lines',
        line=dict(color='#93C5FD', width=2),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        title={'text': "📅 Event Timeline", 'x': 0.5, 'xanchor': 'center'},
        xaxis_title="Date",
        height=400,
        yaxis=dict(visible=False, range=[0.5, 1.5]),
        hovermode='closest'
    )
    
    return fig


def create_credibility_chart(sources):
    """Create credibility distribution chart"""
    credibility_counts = {'high': 0, 'medium': 0, 'low': 0}
    
    for source in sources:
        cred = source.get('credibility', 'medium').lower()
        if cred in credibility_counts:
            credibility_counts[cred] += 1
    
    fig = go.Figure(data=[
        go.Bar(
            x=['High', 'Medium', 'Low'],
            y=[credibility_counts['high'], credibility_counts['medium'], credibility_counts['low']],
            marker_color=['#10B981', '#F59E0B', '#EF4444'],
            text=[credibility_counts['high'], credibility_counts['medium'], credibility_counts['low']],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Source Credibility Distribution",
        xaxis_title="Credibility Level",
        yaxis_title="Number of Sources",
        height=300,
        showlegend=False
    )
    
    return fig


# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    api_key_input = st.text_input(
        "Groq API Key (FREE!)",
        type="password",
        value=st.session_state.api_key,
        help="Get your FREE API key from console.groq.com"
    )
    
    if api_key_input:
        st.session_state.api_key = api_key_input
        st.success("✅ API Key set!")
    
    st.markdown("---")
    
    st.markdown("### 🎯 How It Works")
    st.markdown("""
    1. **Search**: Google News RSS finds articles
    2. **AI Analysis**: Groq Llama 3.3 70B analyzes
    3. **Timeline**: Extracts chronological events
    4. **Verification**: Cross-checks facts
    5. **Visualization**: Interactive dashboard
    """)
    
    st.markdown("---")
    
    st.markdown("### 🚀 Why Groq?")
    st.markdown("""
    - ✅ **100% FREE** - No costs!
    - ✅ **Fast** - Llama 3.3 70B speed
    - ✅ **Powerful** - 70B parameters
    - ✅ **No Credit Card** - Sign up instantly
    """)
    
    st.markdown("---")
    
    st.markdown("### 📚 Example Topics")
    st.markdown("""
    - Chandrayaan-3 Mission
    - OpenAI GPT-4 Launch
    - COP28 Climate Summit
    - SpaceX Starship Test
    - Nobel Prize 2024
    """)
    
    st.markdown("---")
    
    st.markdown("### 🔗 Get Groq API Key")
    st.markdown("[console.groq.com →](https://console.groq.com)")

# ==================== MAIN INTERFACE ====================

st.markdown('<p class="main-header">📰 News Orchestrator</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-Powered Timeline Generator | FREE with Groq Llama 3.3 70B</p>', unsafe_allow_html=True)

# Input Section
st.markdown("### 🔍 Analyze News Event")

col1, col2 = st.columns([4, 1])

with col1:
    topic = st.text_input(
        "Enter Event or Topic",
        placeholder="e.g., Chandrayaan-3 Mission, OpenAI GPT-4 Launch",
        label_visibility="collapsed"
    )

with col2:
    analyze_button = st.button("🚀 Analyze", type="primary", use_container_width=True)

col1, col2, col3 = st.columns([1, 1, 3])
with col2:
    if st.button("🔄 Clear", use_container_width=True):
        st.session_state.analysis_result = None
        st.rerun()

# ==================== ANALYSIS ====================

if analyze_button:
    if not st.session_state.api_key:
        st.error("⚠️ Please enter your Groq API key in the sidebar")
        st.info("💡 Get FREE key at: https://console.groq.com")
    elif not topic:
        st.error("⚠️ Please enter a topic to analyze")
    else:
        with st.spinner("🤖 Analyzing with Groq AI... 30-60 seconds"):
            try:
                # Step 1: Search
                progress_text = st.empty()
                progress_text.text("🔍 Searching for news articles...")
                articles = search_news(topic)
                
                if not articles:
                    st.error("❌ No articles found for this topic")
                else:
                    progress_text.text(f"✅ Found {len(articles)} articles. Analyzing...")
                    
                    # Step 2: Analyze
                    result = analyze_event_with_groq(topic, articles, st.session_state.api_key)
                    st.session_state.analysis_result = result
                    
                    progress_text.empty()
                    st.success("✅ Analysis complete!")
                    st.balloons()
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Check: API key correct, internet connection, topic spelling")

# ==================== RESULTS ====================

if st.session_state.analysis_result:
    result = st.session_state.analysis_result
    
    st.markdown("---")
    
    # Metrics
    st.markdown("### 📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Timeline Events", len(result.get('timeline', [])))
    with col2:
        st.metric("Consistency Score", f"{result.get('consistencyScore', 0)}%")
    with col3:
        st.metric("Sources", len(result.get('sources', [])))
    with col4:
        st.metric("Highlights", len(result.get('keyHighlights', [])))
    
    st.markdown("---")
    
    # Summary
    st.markdown("### 📝 Event Summary")
    st.info(f"**{result.get('eventTitle', 'Event')}**\n\n{result.get('summary', '')}")
    
    st.markdown("---")
    
    # Timeline Viz
    st.markdown("### 📅 Interactive Timeline")
    timeline_fig = create_timeline_visualization(result.get('timeline', []))
    if timeline_fig:
        st.plotly_chart(timeline_fig, use_container_width=True)
    
    # Detailed Timeline
    with st.expander("📋 Detailed Timeline Events", expanded=True):
        for idx, event in enumerate(result.get('timeline', []), 1):
            st.markdown(f"""
            <div class="timeline-item">
                <div class="timeline-date">📅 {event.get('date', 'Unknown')}</div>
                <div class="timeline-milestone">{idx}. {event.get('milestone', 'No milestone')}</div>
                <div class="timeline-details">{event.get('details', 'No details')}</div>
                <div style="margin-top: 0.5rem;">
                    {''.join([f'<span class="source-badge">{src}</span>' for src in event.get('sources', ['N/A'])])}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Highlights & Entities
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ✨ Key Highlights")
        for highlight in result.get('keyHighlights', []):
            st.markdown(f"✅ {highlight}")
    
    with col2:
        st.markdown("### 🏢 Entities Detected")
        entities = result.get('entities', {})
        if entities.get('people'):
            st.markdown(f"**👥 People:** {', '.join(entities['people'][:5])}")
        if entities.get('organizations'):
            st.markdown(f"**🏛️ Orgs:** {', '.join(entities['organizations'][:5])}")
        if entities.get('locations'):
            st.markdown(f"**📍 Locations:** {', '.join(entities['locations'][:5])}")
    
    st.markdown("---")
    
    # Sources
    st.markdown("### 📰 Sources & Credibility")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        sources_df = pd.DataFrame(result.get('sources', []))
        if not sources_df.empty:
            def cred_emoji(c):
                return {'high': '🟢 High', 'medium': '🟡 Medium', 'low': '🔴 Low'}.get(c.lower(), c)
            
            sources_df['credibility'] = sources_df['credibility'].apply(cred_emoji)
            st.dataframe(sources_df, use_container_width=True, hide_index=True)
    
    with col2:
        if not sources_df.empty:
            cred_fig = create_credibility_chart(result.get('sources', []))
            st.plotly_chart(cred_fig, use_container_width=True)
    
    st.markdown("---")
    
    # Discrepancies
    if result.get('discrepancies'):
        st.markdown("### ⚠️ Detected Discrepancies")
        st.warning("\n\n".join([f"- {d}" for d in result['discrepancies']]))
    
    st.markdown("---")
    
    # Export
    st.markdown("### 💾 Export Results")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        json_str = json.dumps(result, indent=2)
        st.download_button(
            "📥 JSON",
            json_str,
            f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "application/json",
            use_container_width=True
        )
    
    with col2:
        if result.get('timeline'):
            timeline_df = pd.DataFrame(result['timeline'])
            st.download_button(
                "📥 Timeline CSV",
                timeline_df.to_csv(index=False),
                f"timeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "text/csv",
                use_container_width=True
            )
    
    with col3:
        report = f"""NEWS ORCHESTRATOR REPORT
Event: {result['eventTitle']}
Date: {datetime.now().strftime('%Y-%m-%d')}

SUMMARY:
{result['summary']}

Powered by Groq (Llama 3.3 70B)
"""
        st.download_button(
            "📥 Report TXT",
            report,
            f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "text/plain",
            use_container_width=True
        )

else:
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        ### 🎯 How to Use
        1. Get FREE Groq API key (console.groq.com)
        2. Enter key in sidebar
        3. Type any news event
        4. Click Analyze
        5. Get timeline in 60 seconds!
        """)
    
    with col2:
        st.success("""
        ### ✨ What You Get
        - **Timeline**: Chronological events
        - **Sources**: Credibility scores
        - **Highlights**: Key facts
        - **Entities**: People, orgs, locations
        - **Verification**: Consistency check
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6B7280; padding: 2rem;'>
    <p><strong>News Orchestrator</strong> - FREE AI Timeline Generator</p>
    <p>Powered by Groq (Llama 3.3 70B) | Built with Streamlit & Python</p>
    <p>🚀 100% FREE | No Credit Card | Instant API Key</p>
    <p style='margin-top: 1rem;'>Made with ❤️ by [Pooja PB] | 2025</p>
</div>
""", unsafe_allow_html=True)