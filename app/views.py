import csv

from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from pyecharts.charts import Pie
from pyecharts import options as opts

from .forms import RecordForm, CategoryForm
from .models import Record, Category
from django.contrib.auth.decorators import login_required
# Create your views here.

# ------------------------------------------------------------
# 函数：user_login
# 说明：处理用户登录逻辑
# ------------------------------------------------------------
def user_login(request):
    """
    用户登录视图：
    - 当请求方法为 POST：说明用户提交了表单，验证有效后执行登录并跳转首页
    - 当请求方法为 GET：首次访问或登录失败后刷新页面，渲染空的登录表单
    """
    if request.method == 'POST':
        # 将 POST 数据绑定到 Django 内置的 AuthenticationForm 中
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():                 # 表单验证通过
            login(request, form.get_user()) # 执行登录（自动写入 session）
            return redirect('index')        # 跳转到首页
    else:
        # GET 请求：生成空表单供用户填写
        form = AuthenticationForm()

    # 渲染模板，将 form 传给 login.html
    return render(request, 'ledger_app/login.html', {'form': form})


# ------------------------------------------------------------
# 函数：user_register
# 说明：处理用户注册逻辑
# ------------------------------------------------------------
def user_register(request):
    """
    用户注册视图：
    - POST：用户提交注册信息，表单验证通过后保存新用户并跳转到登录页
    - GET：首次访问时展示空注册表单
    """
    if request.method == 'POST':
        # 使用 Django 内置的 UserCreationForm 处理注册表单
        form = UserCreationForm(request.POST)
        if form.is_valid():                 # 注册信息有效
            user = form.save()              # 保存到数据库，创建新用户
            print('新用户注册成功：', user.username)
            return redirect('login')        # 注册成功后跳转到登录页面
        else:
            # 注册失败，可以在终端打印错误或在模板中显示 form.errors
            print('注册失败：', form.errors)
    else:
        # GET 请求：渲染空白注册表单
        form = UserCreationForm()

    # 渲染模板，将 form 传给 register.html
    return render(request, 'ledger_app/register.html', {'form': form})
# ------------------------------------------------------------------
# 函数：user_logout
# 说明：处理用户退出登录
# ------------------------------------------------------------------
def user_logout(request):
    """
    用户退出登录视图：
    - 清除当前用户的会话信息（Django 自动处理）
    - 重定向到登录页面
    """
    logout(request)         # 清除当前用户的 session 会话
    return redirect('login')  # 跳转到登录页

# -------------------------------------------------------------
# 首页视图函数：显示当前用户的收入总额、支出总额、当前余额
# -------------------------------------------------------------

@login_required  # 装饰器：强制用户必须登录，未登录会跳转到登录页
def index(request):
    # 查询当前登录用户的所有收入记录（type='income'）
    income = Record.objects.filter(user=request.user, type='income')

    # 查询当前登录用户的所有支出记录（type='expense'）
    expense = Record.objects.filter(user=request.user, type='expense')

    # 计算余额 = 所有收入总和 - 所有支出总和
    balance = sum(r.amount for r in income) - sum(r.amount for r in expense)

    # 渲染首页模板 ledger_app/index.html，并传入上下文数据
    return render(request, 'ledger_app/index.html', {
        'income_total': sum(r.amount for r in income),    # 总收入
        'expense_total': sum(r.amount for r in expense),  # 总支出
        'balance': balance,                               # 当前余额
    })

# ------------------------------------------------------------------
# 函数：add_record
# 说明：处理“添加财务记录”逻辑
# ------------------------------------------------------------------
@login_required  # 强制要求用户登录，未登录自动跳转到 settings.LOGIN_URL
def add_record(request):
    """
    添加收支记录视图：
    1. POST 请求：用户提交表单 -> 验证通过后保存记录 -> 跳转到记录列表
    2. GET 请求：首次访问页面 -> 渲染一个空表单
    """
    if request.method == 'POST':
        form = RecordForm(request.POST)          # 将表单数据绑定到 RecordForm
        if form.is_valid():                      # 表单验证
            record = form.save(commit=False)     # 生成模型实例，但暂不保存到数据库
            record.user = request.user           # 绑定当前登录用户
            record.save()                        # 保存到数据库
            return redirect('record_list')       # 成功后跳转到记录列表
    else:
        form = RecordForm()                      # GET 请求，生成空表单

    # 限制分类字段只显示当前用户的分类
    form.fields['category'].queryset = Category.objects.filter(user=request.user)

    # 渲染模板并传入表单对象
    return render(request, 'ledger_app/add_record.html', {'form': form})


# ------------------------------------------------------------------
# 函数：record_list
# 说明：显示“收支记录”列表
# ------------------------------------------------------------------
@login_required  # 未登录不能查看
def record_list(request):
    """
    记录列表视图：
    - 查询当前用户的所有 Record，按日期倒序排列
    - 传递到模板 records_list.html 进行展示
    """
    records = Record.objects.filter(user=request.user).order_by('-date')
    return render(request, 'ledger_app/records_list.html', {'records': records})

# ------------------------------------------------------------------
# 函数：manage_category
# 说明：分类管理（新增 + 列表展示）
# ------------------------------------------------------------------
@login_required  # 必须登录
def manage_category(request):
    """
    管理分类视图：
    - GET  请求：渲染空白表单 + 当前用户已有分类列表
    - POST 请求：处理新增分类，保存后刷新页面（重定向）
    """
    if request.method == 'POST':
        form = CategoryForm(request.POST)            # 绑定表单数据
        if form.is_valid():                          # 表单验证
            category = form.save(commit=False)       # 创建 Category 实例，但暂不提交
            category.user = request.user             # 绑定当前用户
            category.save()                          # 保存到数据库
            return redirect('manage_category')       # 刷新页面，防止重复提交
    else:
        form = CategoryForm()                        # GET：空表单

    # 查询当前用户的所有分类，用于列表显示
    categories = Category.objects.filter(user=request.user)

    # 渲染模板并传递表单与分类列表
    return render(request, 'ledger_app/categories.html', {
        'form': form,
        'categories': categories
    })


# ------------------------------------------------------------------
# 函数：delete_category_ajax
# 说明：Ajax 异步删除分类
# ------------------------------------------------------------------
@require_POST        # 只允许 POST 请求，避免 GET 意外删除
@login_required      # 必须登录
def delete_category_ajax(request):
    """
    Ajax 删除分类：
    - 前端通过 POST 传递分类 id
    - 若分类存在且属于当前用户，则删除并返回 JSON success
    - 否则返回错误信息
    """
    cat_id = request.POST.get('id')  # 获取前端传来的分类 ID

    try:
        # 确保分类存在且归当前用户所有
        category = Category.objects.get(id=cat_id, user=request.user)
        category.delete()             # 执行删除
        return JsonResponse({'success': True})

    except Category.DoesNotExist:
        # 分类不存在或不属于当前用户，返回错误信息
        return JsonResponse({'success': False, 'error': '分类不存在'})
# ------------------------------------------------------------------
# 函数：export_csv
# 说明：导出当前用户的收支记录为 CSV 文件
# ------------------------------------------------------------------
@login_required  # 必须登录才能导出，防止数据泄露
def export_csv(request):
    """
    导出 CSV 功能：
    - 查询当前登录用户的所有收支记录
    - 使用 Python 内置 csv 模块生成 CSV 响应
    - 设置响应头部为下载文件类型
    """
    # 查询当前用户的所有记录
    records = Record.objects.filter(user=request.user)

    # 创建一个 CSV 响应对象（内容类型为 text/csv）
    response = HttpResponse(content_type='text/csv')

    # 设置响应头，告诉浏览器是个下载文件，文件名为 records.csv
    response['Content-Disposition'] = 'attachment; filename="records.csv"'

    # 创建一个写入 CSV 的 writer 对象
    writer = csv.writer(response)

    # 写入表头（第一行字段名）
    writer.writerow(['日期', '类型', '分类', '金额', '备注'])

    # 写入每一条记录的数据
    for r in records:
        writer.writerow([
            r.date,                    # 记录日期
            r.get_type_display(),     # 收入/支出（使用 get_type_display 显示中文）
            r.category,               # 分类名
            r.amount,                 # 金额
            r.note                    # 备注内容
        ])

    # 返回文件响应，浏览器会自动下载
    return response
# ------------------------------------------------------------------
# 函数：chart_view
# 说明：展示当前用户的收入和支出分类饼图（用 pyecharts 生成）
# ------------------------------------------------------------------
@login_required  # 强制登录才能访问图表页面
def chart_view(request):
    """
    图表统计视图：
    - 按分类统计当前用户的收入和支出金额
    - 分别用饼图展示（使用 pyecharts）
    - 通过 render_embed 嵌入 HTML 页面
    """
    # 获取当前用户的所有收支记录
    records = Record.objects.filter(user=request.user)

    # ----------------------------
    # 1. 处理支出数据（type = 'expense'）
    # ----------------------------
    expense_data = {}  # key: 分类名，value: 金额累加
    for r in records.filter(type='expense'):
        key = r.category.name if r.category else "未分类"  # 防止分类被删除导致空值
        expense_data[key] = expense_data.get(key, 0) + float(r.amount)

    expense_chart = None
    if expense_data:
        pie1 = (
            Pie()
            .add("支出", list(expense_data.items()))  # [(分类1, 金额1), (分类2, 金额2)]
            .set_series_opts(
                label_opts=opts.LabelOpts(formatter="{b}: {d}%")  # 标签格式：分类名 + 百分比
            )
        )
        expense_chart = pie1.render_embed()  # 转为 HTML 嵌入代码

    # ----------------------------
    # 2. 处理收入数据（type = 'income'）
    # ----------------------------
    income_data = {}
    for r in records.filter(type='income'):
        key = r.category.name if r.category else "未分类"
        income_data[key] = income_data.get(key, 0) + float(r.amount)

    income_chart = None
    if income_data:
        pie2 = (
            Pie()
            .add("收入", list(income_data.items()))
            .set_series_opts(
                label_opts=opts.LabelOpts(formatter="{b}: {d}%")
            )
        )
        income_chart = pie2.render_embed()

    # 渲染模板，将两个图表传入 chart.html 页面中
    return render(request, 'ledger_app/chart.html', {
        'expense_chart': expense_chart,
        'income_chart': income_chart
    })


