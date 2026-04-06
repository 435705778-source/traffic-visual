import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# -------------------------------
# 1. 页面配置与初始化
# -------------------------------
st.set_page_config(page_title="算力网络串行调度可视化", layout="wide")

if 'servers' not in st.session_state:
    st.session_state.servers = []
if 'clusters' not in st.session_state:
    st.session_state.clusters = {}
if 'assignments' not in st.session_state:
    st.session_state.assignments = {}
if 'managed_states' not in st.session_state:
    st.session_state.managed_states = {}

# -------------------------------
# 2. 模拟数据：美国州中心坐标
# -------------------------------
US_STATES = {
    'California': {'lat': 36.7783, 'lon': -119.4179},
    'Texas': {'lat': 31.9686, 'lon': -99.9018},
    'Florida': {'lat': 27.6648, 'lon': -81.5158},
    'New York': {'lat': 42.1657, 'lon': -74.9481},
    'Washington': {'lat': 47.7511, 'lon': -120.7401},
    'Illinois': {'lat': 40.6331, 'lon': -89.3985},
    'Virginia': {'lat': 37.4316, 'lon': -78.6569},
    'Oregon': {'lat': 43.8041, 'lon': -120.5542},
    'Ohio': {'lat': 40.4173, 'lon': -82.9071},
    'Georgia': {'lat': 32.1656, 'lon': -82.9001},
}

# -------------------------------
# 3. 侧边栏：控制面板
# -------------------------------
st.sidebar.title("🎛️ 算力调度控制中心")

# --- 1. 建设服务器 ---
st.sidebar.subheader("1. 建设服务器")
selected_location = st.sidebar.selectbox("选择建设地点 (州)", list(US_STATES.keys()))
server_name = st.sidebar.text_input("服务器名称", f"Server_{len(st.session_state.servers)+1}")

if st.sidebar.button("🏗️ 建设服务器"):
    loc = US_STATES[selected_location]
    st.session_state.servers.append({'name': server_name, 'lat': loc['lat'], 'lon': loc['lon'], 'state': selected_location})
    st.sidebar.success(f"✅ {server_name} 已建立在 {selected_location}")

# --- 2. 组建集群 ---
st.sidebar.subheader("2. 组建算力集群")
server_names = [s['name'] for s in st.session_state.servers]
if server_names:
    cluster_name = st.sidebar.text_input("集群名称", "Cluster_A")
    selected_servers = st.sidebar.multiselect("选择服务器加入集群（至少2台）", server_names)
    
    if st.sidebar.button("🔗 创建集群"):
        if len(selected_servers) >= 2:
            st.session_state.clusters[cluster_name] = selected_servers
            st.session_state.assignments[cluster_name] = selected_servers[0]
            st.session_state.managed_states[cluster_name] = []
            st.sidebar.success(f"✅ 集群 {cluster_name} 创建成功")
        else:
            st.sidebar.error("❌ 集群至少需要 2台服务器 才能显示橙色副服务器流量！")
else:
    st.sidebar.info("请先建设服务器")

# --- 3. 流量部署 ---
st.sidebar.subheader("3. 流量部署与调度")
if st.session_state.clusters:
    selected_cluster = st.sidebar.selectbox("选择集群", list(st.session_state.clusters.keys()))
    cluster_servers = st.session_state.clusters[selected_cluster]
    main_server = st.sidebar.selectbox("部署管理模型的主服务器", cluster_servers)
    st.session_state.assignments[selected_cluster] = main_server
    
    managed_states = st.sidebar.multiselect("该集群负责管理的州 (流量来源)", list(US_STATES.keys()), default=st.session_state.managed_states.get(selected_cluster, []))
    st.session_state.managed_states[selected_cluster] = managed_states
else:
    st.sidebar.info("请先创建集群")

# --- 4. 演示 ---
st.sidebar.markdown("---")
if st.sidebar.button("🚀 完成配置并演示", type="primary"):
    st.session_state.show_animation = True
else:
    st.session_state.show_animation = False

# -------------------------------
# 4. 主界面：地图可视化
# -------------------------------
st.title("🌐 算力网络串行调度可视化")

fig = go.Figure()

# 地图背景
fig.add_trace(go.Scattergeo(
    lon=[loc['lon'] for loc in US_STATES.values()],
    lat=[loc['lat'] for loc in US_STATES.values()],
    text=list(US_STATES.keys()),
    mode='markers',
    marker=dict(size=0), 
    name='背景'
))

# 服务器节点
if st.session_state.servers:
    fig.add_trace(go.Scattergeo(
        lon=[s['lon'] for s in st.session_state.servers],
        lat=[s['lat'] for s in st.session_state.servers],
        mode='markers+text',
        text=[s['name'] for s in st.session_state.servers],
        textposition="top center",
        marker=dict(size=15, color='red', symbol='square', line=dict(width=2, color='darkred')),
        name='服务器节点',
        hoverinfo='text'
    ))

# 集群连线
for cname, members in st.session_state.clusters.items():
    member_locs = [s for s in st.session_state.servers if s['name'] in members]
    for i in range(len(member_locs)):
        for j in range(i+1, len(member_locs)):
            fig.add_trace(go.Scattergeo(
                lon=[member_locs[i]['lon'], member_locs[j]['lon']],
                lat=[member_locs[i]['lat'], member_locs[j]['lat']],
                mode='lines',
                line=dict(width=2, color='gray', dash='dash'),
                opacity=0.5,
                showlegend=False,
                hoverinfo='none'
            ))

fig.update_layout(
    geo=dict(scope='usa', projection=dict(type='albers usa'), showland=True, landcolor='rgb(243,243,243)', countrycolor='rgb(200,200,200)'),
    width=1000, height=700, margin={"r":0,"t":0,"l":0,"b":0}
)

# -------------------------------
# 5. 动画核心（完全符合新需求）
# -------------------------------
if st.session_state.show_animation:
    frames = []
    total_steps = 120  # 动画总帧数，保证流畅

    for step in range(total_steps):
        frame_data = []
        progress = step / total_steps

        # 定义三个阶段的边界
        stage1_end = 1/3   # 0.3333
        stage2_end = 2/3   # 0.6667

        for cluster_name, target_states in st.session_state.managed_states.items():
            if not target_states:
                continue

            # 获取主服务器和所有副服务器
            main_srv = next(s for s in st.session_state.servers if s['name'] == st.session_state.assignments[cluster_name])
            sub_srvs = [s for s in st.session_state.servers if s['name'] in st.session_state.clusters[cluster_name] and s != main_srv]

            # ========= 阶段1：所有州 → 主服务器（蓝色汇聚） =========
            if progress <= stage1_end:
                p = progress / stage1_end  # 插值系数 0→1
                for state in target_states:
                    slon, slat = US_STATES[state]['lon'], US_STATES[state]['lat']
                    x = slon + (main_srv['lon'] - slon) * p
                    y = slat + (main_srv['lat'] - slat) * p
                    frame_data.append(go.Scattergeo(
                        lon=[x], lat=[y], mode='markers',
                        marker=dict(size=10, color='blue'),
                        showlegend=False, hoverinfo='none'
                    ))

            # ========= 阶段2：主服务器 → 副服务器（紫色） + 主服务器 → 所有州（绿色） =========
            elif progress <= stage2_end:
                p = (progress - stage1_end) / (stage2_end - stage1_end)  # 0→1

                # 2.1 主服务器 → 每个副服务器（紫色）
                for sub in sub_srvs:
                    x = main_srv['lon'] + (sub['lon'] - main_srv['lon']) * p
                    y = main_srv['lat'] + (sub['lat'] - main_srv['lat']) * p
                    frame_data.append(go.Scattergeo(
                        lon=[x], lat=[y], mode='markers',
                        marker=dict(size=9, color='purple'),
                        showlegend=False, hoverinfo='none'
                    ))

                # 2.2 主服务器 → 每个管理州（绿色返回）
                for state in target_states:
                    t_lon, t_lat = US_STATES[state]['lon'], US_STATES[state]['lat']
                    x = main_srv['lon'] + (t_lon - main_srv['lon']) * p
                    y = main_srv['lat'] + (t_lat - main_srv['lat']) * p
                    frame_data.append(go.Scattergeo(
                        lon=[x], lat=[y], mode='markers',
                        marker=dict(size=10, color='green'),
                        showlegend=False, hoverinfo='none'
                    ))

            # ========= 阶段3：所有副服务器 → 所有州（橙色返回） =========
            else:
                p = (progress - stage2_end) / (1 - stage2_end)  # 0→1
                # 每个副服务器向每个管理州发送返回流量
                for sub in sub_srvs:
                    sub_lon, sub_lat = sub['lon'], sub['lat']
                    for state in target_states:
                        t_lon, t_lat = US_STATES[state]['lon'], US_STATES[state]['lat']
                        x = sub_lon + (t_lon - sub_lon) * p
                        y = sub_lat + (t_lat - sub_lat) * p
                        frame_data.append(go.Scattergeo(
                            lon=[x], lat=[y], mode='markers',
                            marker=dict(size=10, color='orange'),
                            showlegend=False, hoverinfo='none'
                        ))

        frames.append(go.Frame(data=frame_data, name=str(step)))

    fig.frames = frames
    fig.update_layout(updatemenus=[{
        'type': 'buttons',
        'buttons': [{'label': '▶️ 播放串行流量', 'method': 'animate', 'args': [None, {'frame': {'duration': 70, 'redraw': True}, 'fromcurrent': True}]}]
    }])
    st.success("主服务器同时分发（紫色）和返回结果（绿色）→ 所有副服务器返回结果（橙色）")

st.plotly_chart(fig, use_container_width=True)

# --- 状态栏 ---
st.markdown("### 📊 当前配置状态")
col1, col2, col3 = st.columns(3)
with col1:
    st.write(f"服务器总数：{len(st.session_state.servers)}")
with col2:
    st.write(f"集群总数：{len(st.session_state.clusters)}")
with col3:
    st.write(f"管理州总数：{sum(len(v) for v in st.session_state.managed_states.values())}")