import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime


# 初始化数据库
def init_database():
    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bmi_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            height REAL NOT NULL,
            weight REAL NOT NULL,
            bmi_value REAL NOT NULL,
            health_status TEXT NOT NULL,
            record_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


# 计算BMI和健康状态
def calculate_bmi(height, weight):
    bmi = round(weight / (height ** 2), 2)

    if bmi < 18.5:
        status = "体重过轻"
    elif 18.5 <= bmi < 24:
        status = "正常体重"
    elif 24 <= bmi < 28:
        status = "超重"
    else:
        status = "肥胖"

    return bmi, status


# 获取健康建议
def get_health_advice(bmi):
    if bmi < 18.5:
        return "建议增加营养摄入，适当增重"
    elif 18.5 <= bmi < 24:
        return "保持健康饮食和运动习惯！"
    elif 24 <= bmi < 28:
        return "建议适当控制饮食，增加运动"
    else:
        return "建议咨询医生或营养师，制定减重计划"


# === 数据库操作函数 ===

# 数据新增
def add_record(username, height, weight):
    bmi, status = calculate_bmi(height, weight)

    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bmi_records (username, height, weight, bmi_value, health_status)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, height, weight, bmi, status))

    conn.commit()
    record_id = cursor.lastrowid
    conn.close()

    return record_id


# 数据读取与连接
def get_all_records():
    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM bmi_records ORDER BY record_date DESC')
    records = cursor.fetchall()
    conn.close()
    return records


def get_user_records(username):
    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM bmi_records 
        WHERE username = ? 
        ORDER BY record_date DESC
    ''', (username,))
    records = cursor.fetchall()
    conn.close()
    return records


# 数据删除
def delete_record(record_id):
    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bmi_records WHERE record_id = ?', (record_id,))
    conn.commit()
    conn.close()


# 数据更新
def update_record(record_id, height, weight):
    bmi, status = calculate_bmi(height, weight)

    conn = sqlite3.connect('bmi_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE bmi_records 
        SET height = ?, weight = ?, bmi_value = ?, health_status = ?
        WHERE record_id = ?
    ''', (height, weight, bmi, status, record_id))

    conn.commit()
    conn.close()


# 主应用
def main():
    st.set_page_config(
        page_title="BMI健康管理系统",
        page_icon="🏥",
        layout="wide"
    )

    # 初始化数据库
    init_database()

    st.title("🏥 BMI健康管理系统")
    st.markdown("---")

    # 侧边栏导航
    menu = ["BMI计算器", "我的记录", "数据管理", "数据分析"]
    choice = st.sidebar.selectbox("导航菜单", menu)

    if choice == "BMI计算器":
        show_bmi_calculator()
    elif choice == "我的记录":
        show_my_records()
    elif choice == "数据管理":
        show_data_management()
    elif choice == "数据分析":
        show_data_analysis()


def show_bmi_calculator():
    st.header("📊 BMI计算器")

    # 用户输入
    username = st.text_input("您的姓名", placeholder="请输入您的姓名")

    col1, col2 = st.columns(2)

    with col1:
        height = st.number_input(
            "身高 (米)",
            min_value=0.5,
            max_value=2.5,
            value=1.7,
            step=0.01,
            help="请输入您的身高，单位：米"
        )

    with col2:
        weight = st.number_input(
            "体重 (千克)",
            min_value=10.0,
            max_value=200.0,
            value=65.0,
            step=0.1,
            help="请输入您的体重，单位：千克"
        )

    # 计算和显示结果
    if st.button("计算BMI"):
        if height <= 0:
            st.error("身高必须大于零！")
        elif not username:
            st.warning("请输入您的姓名！")
        else:
            # 计算BMI
            bmi, status = calculate_bmi(height, weight)
            advice = get_health_advice(bmi)

            # 显示结果
            st.success(f"**{username}**，您的BMI指数为: **{bmi:.1f}**")

            # 显示健康状态和建议
            if status == "体重过轻":
                st.warning(f"{status} - {advice}")
            elif status == "正常体重":
                st.success(f"{status} - {advice}")
            elif status == "超重":
                st.warning(f"{status} - {advice}")
            else:
                st.error(f"{status} - {advice}")

            # 进度条显示
            progress_value = min(bmi / 30, 1.0)
            st.progress(progress_value)

            # 保存记录
            record_id = add_record(username, height, weight)
            st.info(f"记录已保存！记录ID: {record_id}")


def show_my_records():
    st.header("📋 我的记录")

    # 用户选择
    username = st.text_input("查看用户记录", placeholder="请输入要查看的用户名")

    if username:
        records = get_user_records(username)

        if records:
            # 显示记录表格
            df = pd.DataFrame(records,
                              columns=['记录ID', '用户名', '身高', '体重', 'BMI', '健康状态', '记录日期'])

            # 格式化显示
            display_df = df[['记录ID', '身高', '体重', 'BMI', '健康状态', '记录日期']].copy()
            display_df['身高'] = display_df['身高'].round(2)
            display_df['体重'] = display_df['体重'].round(1)
            display_df['BMI'] = display_df['BMI'].round(1)

            st.dataframe(display_df, use_container_width=True)

            # 显示统计信息
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("总记录数", len(records))
            with col2:
                avg_bmi = df['BMI'].mean()
                st.metric("平均BMI", f"{avg_bmi:.1f}")
            with col3:
                latest_bmi = df.iloc[0]['BMI']
                st.metric("最新BMI", f"{latest_bmi:.1f}")
        else:
            st.info(f"用户 '{username}' 暂无记录")


def show_data_management():
    st.header("⚙️ 数据管理")

    tab1, tab2 = st.tabs(["更新记录", "删除记录"])

    with tab1:
        st.subheader("更新记录")

        record_id = st.number_input("记录ID", min_value=1, step=1, key="update_id")
        new_height = st.number_input("新身高", min_value=0.5, max_value=2.5, value=1.7, step=0.01)
        new_weight = st.number_input("新体重", min_value=10.0, max_value=200.0, value=65.0, step=0.1)

        if st.button("更新记录"):
            update_record(record_id, new_height, new_weight)
            st.success("记录更新成功！")

    with tab2:
        st.subheader("删除记录")

        record_id = st.number_input("要删除的记录ID", min_value=1, step=1, key="delete_id")

        if st.button("删除记录"):
            delete_record(record_id)
            st.success("记录删除成功！")

        # 批量删除选项
        st.subheader("批量删除")
        username = st.text_input("删除用户所有记录", placeholder="请输入用户名")

        if st.button("删除该用户所有记录"):
            if username:
                records = get_user_records(username)
                for record in records:
                    delete_record(record[0])
                st.success(f"已删除用户 '{username}' 的所有记录")


def show_data_analysis():
    st.header("📈 数据分析")

    # 获取所有记录
    records = get_all_records()

    if not records:
        st.info("暂无数据可供分析")
        return

    # 转换为DataFrame
    df = pd.DataFrame(records,
                      columns=['记录ID', '用户名', '身高', '体重', 'BMI', '健康状态', '记录日期'])

    # 总体统计
    st.subheader("总体统计")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("总记录数", len(df))
    with col2:
        st.metric("用户数量", df['用户名'].nunique())
    with col3:
        st.metric("平均BMI", f"{df['BMI'].mean():.1f}")
    with col4:
        st.metric("记录日期范围", f"{df['记录日期'].min()[:10]} 至 {df['记录日期'].max()[:10]}")

    # 健康状态分布 - 使用Streamlit内置图表
    st.subheader("健康状态分布")
    status_count = df['健康状态'].value_counts()

    # 显示为条形图
    st.bar_chart(status_count)

    # 同时显示具体数字
    for status, count in status_count.items():
        st.write(f"- {status}: {count} 人")

    # BMI分布直方图
    st.subheader("BMI分布")

    # 创建简单的直方图
    hist_values = pd.cut(df['BMI'], bins=10).value_counts().sort_index()
    st.bar_chart(hist_values)

    # 用户选择
    username = st.selectbox("选择用户查看详情", ["所有用户"] + list(df['用户名'].unique()))

    if username == "所有用户":
        # 显示所有用户数据
        st.subheader("所有用户数据")
        st.dataframe(df[['用户名', '身高', '体重', 'BMI', '健康状态', '记录日期']])
    else:
        # 单个用户的数据
        user_df = df[df['用户名'] == username].copy()
        user_df = user_df.sort_values('记录日期')

        st.subheader(f"用户 '{username}' 的详细记录")
        st.dataframe(user_df[['记录ID', '身高', '体重', 'BMI', '健康状态', '记录日期']])

        if len(user_df) > 1:
            # 使用折线图显示趋势
            st.subheader(f"用户 '{username}' 的BMI趋势")

            # 创建趋势数据
            trend_data = user_df[['记录日期', 'BMI']].copy()
            trend_data = trend_data.set_index('记录日期')

            st.line_chart(trend_data)

            # 显示统计信息
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("记录次数", len(user_df))
            with col2:
                st.metric("BMI变化", f"{user_df['BMI'].iloc[-1] - user_df['BMI'].iloc[0]:+.1f}")
            with col3:
                st.metric("当前状态", user_df['健康状态'].iloc[0])


if __name__ == "__main__":
    main()