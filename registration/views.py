from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from .forms import RegistrantForm
from .models import Registrant
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime

def register(request):
    if request.method == 'POST':
        form = RegistrantForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('success')
    else:
        form = RegistrantForm()

    return render(request, 'registration/register.html', {'form': form})


def success(request):
    return render(request, 'registration/success.html')


@staff_member_required
def registrations_list(request):
    """View all registrations with export options"""
    registrants = Registrant.objects.all().order_by('-submitted_at')
    
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    occupation_filter = request.GET.get('occupation', '')
    search_query = request.GET.get('search', '')
    
    # Apply filters
    if status_filter:
        registrants = registrants.filter(status=status_filter)
    if occupation_filter:
        registrants = registrants.filter(occupation=occupation_filter)
    if search_query:
        registrants = registrants.filter(
            first_name__icontains=search_query
        ) | registrants.filter(
            last_name__icontains=search_query
        ) | registrants.filter(
            contact__icontains=search_query
        )
    
    context = {
        'registrants': registrants,
        'total_count': Registrant.objects.count(),
        'filtered_count': registrants.count(),
        'status_filter': status_filter,
        'occupation_filter': occupation_filter,
        'search_query': search_query,
    }
    
    return render(request, 'registration/registrations_list.html', context)


@staff_member_required
def export_excel(request):
    """Export registrations to Excel"""
    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Registrations"
    
    # Define styles
    header_fill = PatternFill(start_color="667eea", end_color="667eea", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Headers
    headers = [
        'ID', 'Title', 'First Name', 'Last Name', 'Contact', 'Status',
        'Occupation', 'Institution', 'Level', 'Profession',
        'Question Type', 'Question Text', 'Has Audio', 'Submitted At'
    ]
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
    
    # Get filtered data
    registrants = Registrant.objects.all().order_by('-submitted_at')
    
    status_filter = request.GET.get('status', '')
    occupation_filter = request.GET.get('occupation', '')
    search_query = request.GET.get('search', '')
    
    if status_filter:
        registrants = registrants.filter(status=status_filter)
    if occupation_filter:
        registrants = registrants.filter(occupation=occupation_filter)
    if search_query:
        registrants = registrants.filter(
            first_name__icontains=search_query
        ) | registrants.filter(
            last_name__icontains=search_query
        ) | registrants.filter(
            contact__icontains=search_query
        )
    
    # Data rows
    for row_num, reg in enumerate(registrants, 2):
        data = [
            reg.id,
            reg.title,
            reg.first_name,
            reg.last_name,
            reg.contact,
            reg.status,
            reg.occupation,
            reg.institution or '',
            reg.level or '',
            reg.profession or '',
            reg.question_type,
            reg.question_text or '',
            'Yes' if reg.question_audio else 'No',
            reg.submitted_at.strftime('%Y-%m-%d %H:%M:%S')
        ]
        
        for col_num, value in enumerate(data, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = value
            cell.border = border
            cell.alignment = Alignment(vertical='center')
    
    # Adjust column widths
    column_widths = [5, 8, 15, 15, 15, 10, 12, 20, 15, 20, 12, 30, 10, 20]
    for col_num, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_num)].width = width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f'registrations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    response['Content-Disposition'] = f'attachment; filename={filename}'
    
    wb.save(response)
    return response


@staff_member_required
def export_pdf(request):
    """Export registrations to PDF"""
    response = HttpResponse(content_type='application/pdf')
    filename = f'registrations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    response['Content-Disposition'] = f'attachment; filename={filename}'
    
    # Create PDF
    doc = SimpleDocTemplate(response, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    # Title
    title = Paragraph("Event Registrations Report", title_style)
    elements.append(title)
    
    # Summary info
    total_count = Registrant.objects.count()
    summary = Paragraph(
        f"<b>Total Registrations:</b> {total_count} | "
        f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles['Normal']
    )
    elements.append(summary)
    elements.append(Spacer(1, 20))
    
    # Get filtered data
    registrants = Registrant.objects.all().order_by('-submitted_at')
    
    status_filter = request.GET.get('status', '')
    occupation_filter = request.GET.get('occupation', '')
    search_query = request.GET.get('search', '')
    
    if status_filter:
        registrants = registrants.filter(status=status_filter)
    if occupation_filter:
        registrants = registrants.filter(occupation=occupation_filter)
    if search_query:
        registrants = registrants.filter(
            first_name__icontains=search_query
        ) | registrants.filter(
            last_name__icontains=search_query
        ) | registrants.filter(
            contact__icontains=search_query
        )
    
    # Table data
    data = [['#', 'Name', 'Contact', 'Status', 'Occupation', 'Question Type', 'Date']]
    
    for idx, reg in enumerate(registrants, 1):
        name = f"{reg.title} {reg.first_name} {reg.last_name}"
        occupation = reg.occupation
        if reg.occupation == 'Student':
            occupation += f"\n({reg.institution})"
        elif reg.occupation == 'Worker':
            occupation += f"\n({reg.profession})"
        
        data.append([
            str(idx),
            name,
            reg.contact,
            reg.status,
            occupation,
            reg.question_type,
            reg.submitted_at.strftime('%Y-%m-%d')
        ])
    
    # Create table
    table = Table(data, colWidths=[0.4*inch, 1.5*inch, 1.2*inch, 0.9*inch, 1.3*inch, 0.9*inch, 0.9*inch])
    
    # Table style
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    return response