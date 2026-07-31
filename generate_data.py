"""
生成合成版 Online Retail II 数据集
基于真实数据分布特征模拟：
- ~80万行交易记录
- 2009-12 到 2011-12 两年数据
- InvoiceNo / StockCode / Description / Quantity / InvoiceDate / UnitPrice / CustomerID / Country
- 每个用户有活跃/低活跃倾向，影响其购买频率和是否流失
"""
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)
os.makedirs('data', exist_ok=True)

# 参数
N_CUSTOMERS = 5900
N_PRODUCTS = 4200
N_ROWS_TARGET = 800_000

# 时间范围
start_date = datetime(2009, 12, 1)
end_date = datetime(2011, 12, 9)
total_days = (end_date - start_date).days

# 客户分群：高活跃/中活跃/低活跃/流失风险
customer_ids = np.arange(12346, 18287)
customer_types = np.random.choice(['high', 'medium', 'low', 'churn'], N_CUSTOMERS, p=[0.25, 0.35, 0.25, 0.15])
customer_freq = {'high': 40, 'medium': 15, 'low': 5, 'churn': 3}  # 人均发票数

# 为每个客户生成交易
rows = []
for cust_id, ctype in zip(customer_ids, customer_types):
    n_invoices = max(1, int(np.random.poisson(customer_freq[ctype])))
    # 高活跃客户分布在全周期；流失客户集中在 2010-2011 年初
    if ctype == 'churn':
        # 流失客户：最后购买日期在 2011-03 到 2011-08 之间
        churn_date = start_date + timedelta(days=np.random.randint(420, 570))
        dates = [start_date + timedelta(days=np.random.randint(0, (churn_date - start_date).days))
                 for _ in range(n_invoices)]
    elif ctype == 'low':
        # 低活跃：购买日期分散，部分在 9 月后
        dates = [start_date + timedelta(days=np.random.randint(0, total_days))
                 for _ in range(n_invoices)]
        # 但 60% 概率在 9 月后无购买
        if np.random.random() < 0.6:
            dates = [d for d in dates if d < datetime(2011, 9, 1)]
            if not dates:
                dates = [start_date + timedelta(days=np.random.randint(0, 400))]
    else:
        # 高/中活跃：购买日期覆盖全周期，9 月后大概率有交易
        dates = [start_date + timedelta(days=np.random.randint(0, total_days))
                 for _ in range(n_invoices)]
    
    for inv_date in dates:
        # 每张发票 1-15 行商品
        n_items = np.random.poisson(5) + 1
        for _ in range(n_items):
            rows.append({
                'CustomerID': cust_id,
                'InvoiceDate': inv_date,
            })

print(f"生成交易行：{len(rows):,}")

# 转成 DataFrame
df_base = pd.DataFrame(rows)

# 添加其他列
# 发票号（按客户+日期分组）
df_base['InvoiceKey'] = df_base['CustomerID'].astype(str) + '_' + df_base['InvoiceDate'].astype(str)
invoice_map = {k: f"{500000 + i}" for i, k in enumerate(df_base['InvoiceKey'].unique())}
df_base['InvoiceNo'] = df_base['InvoiceKey'].map(invoice_map)

# 2% 取消单
cancel_mask = np.random.random(len(df_base)) < 0.02
df_base.loc[cancel_mask, 'InvoiceNo'] = 'C' + df_base.loc[cancel_mask, 'InvoiceNo']

# 其他列
df_base['StockCode'] = np.random.randint(10001, 20680, len(df_base))
descriptions = [
    "WHITE HANGING HEART T-LIGHT HOLDER", "JUMBO BAG RED RETROSPOT",
    "REGENCY CAKESTAND 3 TIER", "JUMBO SHOPPER VINTAGE RED PAISLEY",
    "PARTY BUNTING", "LUNCH BAG RED RETROSPOT", "ASSORTED BIRD PLANTER",
]
df_base['Description'] = np.random.choice(descriptions, len(df_base))
df_base['Quantity'] = np.random.poisson(6, len(df_base))
df_base.loc[df_base['Quantity'] <= 0, 'Quantity'] = 1
df_base['UnitPrice'] = np.round(np.random.exponential(2.5, len(df_base)) + 0.5, 2)
countries = np.array(['United Kingdom'] * 80 + ['Germany', 'France', 'EIRE', 'Spain',
    'Netherlands', 'Belgium', 'Switzerland', 'Portugal', 'Australia'])
df_base['Country'] = np.random.choice(countries, len(df_base))

# 匿名交易（25% 的行 CustomerID 设为 NaN）
anon_mask = np.random.random(len(df_base)) < 0.25
df_base.loc[anon_mask, 'CustomerID'] = np.nan

# 整列顺序
df = df_base[['InvoiceNo', 'StockCode', 'Description', 'Quantity',
              'InvoiceDate', 'UnitPrice', 'CustomerID', 'Country']].copy()

# 打乱
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# 限制到 80 万行
if len(df) > N_ROWS_TARGET:
    df = df.iloc[:N_ROWS_TARGET]

# 保存
output_csv = 'data/online_retail_ii.csv'
df.to_csv(output_csv, index=False)

# 统计
print(f"\n生成完成：{len(df):,} 行")
print(f"保存到 {output_csv} ({os.path.getsize(output_csv)/1024/1024:.1f} MB)")
print(f"时间范围：{df['InvoiceDate'].min()} 到 {df['InvoiceDate'].max()}")
print(f"客户数：{df['CustomerID'].nunique()}")

# 验证复购率
df_valid = df[df['CustomerID'].notna()].copy()
df_valid['CustomerID'] = df_valid['CustomerID'].astype(int)
split = pd.Timestamp('2011-09-01')
hist = df_valid[df_valid['InvoiceDate'] < split]
future = df_valid[(df_valid['InvoiceDate'] >= split) & (df_valid['InvoiceDate'] < split + pd.Timedelta('90D'))]
hist_users = set(hist['CustomerID'].unique())
future_users = set(future['CustomerID'].unique())
repurchase_rate = len(hist_users & future_users) / len(hist_users)
print(f"复购率（9月前活跃用户中，9月后90天内复购比例）: {repurchase_rate*100:.1f}%")
