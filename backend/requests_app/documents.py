from io import BytesIO

from django.utils import timezone
from django.utils.html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as PdfImage
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import ReplacementRequest


def build_signed_explanation_letter(item):
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet

    if item.department_signed_by is None or item.department_signed_at is None:
        raise ValueError('This explanation letter has not been digitally signed.')
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ExplanationTitle', parent=styles['Title'], fontName='Times-Bold',
                              fontSize=15, leading=20, alignment=TA_CENTER, spaceAfter=20))
    styles.add(ParagraphStyle(name='ExplanationBody', parent=styles['BodyText'], fontName='Times-Roman',
                              fontSize=11, leading=17, spaceAfter=12))
    def p(value):
        return escape(str(value or '')).replace('\n', '<br/>')

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, rightMargin=25*mm, leftMargin=25*mm,
                            topMargin=22*mm, bottomMargin=22*mm,
                            title=f'Request {item.pk} signed explanation letter')
    full_name = item.student.get_full_name() or item.student.username
    signed_name = item.department_signed_by.get_full_name() or item.department_signed_by.username
    with item.department_signature.open('rb') as signature_file:
        signature_image = PdfImage(BytesIO(signature_file.read()), width=55*mm, height=16.5*mm)
    story = [
        Paragraph('LETTER OF EXPLANATION FOR STUDENT ID REPLACEMENT', styles['ExplanationTitle']),
        Paragraph(f'Date: {timezone.localtime(item.created_at).strftime("%B %d, %Y")}', styles['BodyText']),
        Paragraph(f'To: Department Head, {p(item.student.department)}<br/>Dalubhasaan ng Lungsod ng Lucena', styles['BodyText']),
        Spacer(1, 10), Paragraph('Dear Department Head,', styles['BodyText']),
        Paragraph(f'I am {p(full_name)}, Student ID {p(item.student.student_id)}, from {p(item.student.department)}. I am requesting a replacement Student ID because my ID was {p(item.get_loss_type_display().lower())}.', styles['ExplanationBody']),
        Paragraph(p(item.explanation), styles['ExplanationBody']),
        Paragraph('I certify that the information above is true and respectfully request your review and approval of my replacement ID request.', styles['ExplanationBody']),
        Spacer(1, 12), Paragraph(f'Respectfully,<br/><br/>{p(full_name)}<br/>Student ID: {p(item.student.student_id)}<br/>Department: {p(item.student.department)}', styles['BodyText']),
        Spacer(1, 34),
        KeepTogether([
            Table([
                [Paragraph('<b>Department Head review:</b>', styles['BodyText']), signature_image],
                ['', Paragraph(
                    f'<b>/s/ {p(signed_name)}</b><br/>Department Head, {p(item.student.department)}'
                    f'<br/>Signed on {timezone.localtime(item.department_signed_at).strftime("%B %d, %Y at %I:%M %p %Z")}',
                    styles['BodyText'],
                )],
            ], colWidths=[58*mm, 107*mm], style=TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
                ('LINEBELOW', (1, 0), (1, 0), 0.8, colors.black),
                ('LEFTPADDING', (0, 0), (-1, -1), 2),
                ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ])),
        ]),
    ]
    doc.build(story)
    return buf.getvalue()


def build_school_id_endorsement_letter(item):
    approval = item.history.filter(
        to_status=ReplacementRequest.Status.APPROVED,
    ).select_related('changed_by').last()
    approver = 'Office of the Student Affairs and Services'
    approved_date = ''
    if approval:
        if approval.changed_by:
            approver = approval.changed_by.get_full_name() or approval.changed_by.username
        approved_date = approval.created_at.strftime('%B %d, %Y')

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Letterhead', parent=styles['Normal'], alignment=TA_CENTER,
                              fontName='Helvetica-Bold', fontSize=12, leading=15, spaceAfter=2))
    styles.add(ParagraphStyle(name='Office', parent=styles['Normal'], alignment=TA_CENTER,
                              fontName='Helvetica-Bold', fontSize=9, leading=12))
    styles.add(ParagraphStyle(name='BodyCopy', parent=styles['BodyText'], fontName='Times-Roman',
                              fontSize=10, leading=14, spaceAfter=7))
    styles.add(ParagraphStyle(name='DocumentTitle', parent=styles['Heading2'], alignment=TA_CENTER,
                              fontName='Times-Bold', fontSize=15, leading=20, spaceBefore=12, spaceAfter=14))
    styles.add(ParagraphStyle(name='Control', parent=styles['Normal'], alignment=TA_RIGHT,
                              fontName='Helvetica', fontSize=9))
    def p(value):
        return escape(str(value or '')).replace('\n', '<br/>')

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=22*mm, leftMargin=22*mm,
                            topMargin=15*mm, bottomMargin=16*mm,
                            title=f'{item.control_number} School ID Endorsement Letter')
    story = [
        Paragraph('DALUBHASAAN NG LUNGSOD NG LUCENA', styles['Letterhead']),
        Paragraph('<i>(formerly City College of Lucena)</i>', styles['Office']),
        Spacer(1, 3),
        Paragraph('OFFICE OF THE STUDENT AFFAIRS AND SERVICES', styles['Office']),
        Paragraph('City Hall Annex Compound, Brgy. Isabang, Lucena City (4301)', styles['Office']),
        Paragraph('Tel. No. &amp; Telefax No. (042) 797-1671 &nbsp; student_affairs@dll.edu.ph', styles['Office']),
    ]
    rule = Table([['']], colWidths=[166*mm], rowHeights=[0.5])
    rule.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 0.8, colors.black)]))
    story += [Spacer(1, 4), rule, Spacer(1, 16),
              Paragraph(f'<b>Control No. {p(item.control_number)}</b>', styles['Control']),
              Paragraph('School ID Endorsement Letter', styles['DocumentTitle']),
              Paragraph('<b>Life Studio</b><br/>Enriquez St. cor Trinidad St.<br/>Brgy. 1, Lucena City', styles['BodyCopy']),
              Paragraph(f'This is to endorse <b>{p(" ".join(filter(None, (item.student_given_name, item.middle_initial, item.student_last_name))) )}</b>, a student of <b>{p(item.course_year)}</b>, of Dalubhasaan ng Lungsod ng Lucena for the printing of a new School Identification Card containing the following student information:', styles['BodyCopy']),
              Spacer(1, 3)]
    rows = [
        ('LRN Number', item.lrn_number), ('DLL Student number', item.studio_form_student_id),
        ('Last Name', item.student_last_name), ('Given Name', item.student_given_name),
        ('Middle Initial', item.middle_initial),
        ('Birth Date', item.birth_date.strftime('%B %d, %Y') if item.birth_date else ''),
        ('Contact Number', item.contact_number), ('Department', item.studio_form_department),
        ('Academic Year', item.academic_year), ('Contact Person', item.contact_person),
        ("Contact Person's number", item.contact_person_number),
        ("Contact Person's Address", item.contact_person_address),
    ]
    table = Table([[Paragraph(p(label), styles['BodyText']), Paragraph(p(value), styles['BodyText'])]
                   for label, value in rows], colWidths=[55*mm, 111*mm], rowHeights=None)
    table.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('LINEBELOW', (0, 0), (-1, -1), 0.35, colors.HexColor('#888888')),
                               ('LEFTPADDING', (0, 0), (-1, -1), 4),
                               ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                               ('TOPPADDING', (0, 0), (-1, -1), 4),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    story += [table, Spacer(1, 30)]
    signatures = Table([
        [Paragraph(p(item.student_signature_name), styles['BodyText']), ''],
        ['________________________________', ''],
        [Paragraph("Student's Signature over Printed Name", styles['Office']), ''],
        ['', Paragraph('<b>APPROVED</b>', styles['Office'])],
        ['', Paragraph(p(approver), styles['Office'])],
        ['', Paragraph('Office of the Student Affairs and Services', styles['Office'])],
        ['', Paragraph(f'Date: {p(approved_date)}', styles['Office'])],
    ], colWidths=[83*mm, 83*mm])
    signatures.setStyle(TableStyle([('ALIGN', (0, 0), (0, -1), 'CENTER'),
                                   ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                                   ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
                                   ('TOPPADDING', (0, 0), (-1, -1), 3),
                                   ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    story.append(signatures)
    doc.build(story)
    return buffer.getvalue()
