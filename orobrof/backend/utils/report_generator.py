import os
import time
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, HRFlowable
from reportlab.lib import colors
from reportlab.lib.colors import HexColor

class ReportGenerator:
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
    def generate_report(self, target_url, findings):
        """
        Generate a professional PDF security report.
        """
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        filename = f"Security_Report_{int(time.time())}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )
        
        # Container for PDF elements
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=HexColor('#2563eb'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=12,
            textColor=HexColor('#1e40af'),
            spaceAfter=6,
            spaceBefore=6,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=10,
            textColor=HexColor('#374151'),
            spaceAfter=6,
        )
        
        code_style = ParagraphStyle(
            'Code',
            parent=styles['Code'],
            fontSize=8,
            textColor=HexColor('#1f2937'),
            backColor=HexColor('#f3f4f6'),
            leftIndent=20,
            spaceAfter=10,
        )
        
        # Title
        story.append(Paragraph("🛡️ Ouroboros Security Audit Report", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Executive Information
        info_data = [
            ['Target:', target_url],
            ['Date:', timestamp],
            ['Total Findings:', str(len(findings))],
        ]
        info_table = Table(info_data, colWidths=[1.5*inch, 4.5*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#e5e7eb')),
            ('TEXTCOLOR', (0, 0), (-1, -1), HexColor('#1f2937')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Paragraph(
            "The Ouroboros Autonomous System performed a deep-dive security assessment of the target application. "
            "The scan utilized intelligent context analysis, active crawling, and multi-vector payload injection.",
            body_style
        ))
        story.append(Spacer(1, 0.2*inch))
        
        # Risk Rating Summary
        critical_count = len([f for f in findings if f.get('severity') == 'CRITICAL'])
        high_count = len([f for f in findings if f.get('severity') == 'HIGH'])
        medium_count = len([f for f in findings if f.get('severity') == 'MEDIUM'])
        low_count = len([f for f in findings if f.get('severity') == 'LOW'])
        
        risk_data = [
            ['Severity', 'Count'],
            ['🔴 Critical', str(critical_count)],
            ['🟠 High', str(high_count)],
            ['🟡 Medium', str(medium_count)],
            ['🔵 Low', str(low_count)],
        ]
        
        risk_table = Table(risk_data, colWidths=[2*inch, 1*inch])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('#f9fafb')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(risk_table)
        story.append(Spacer(1, 0.3*inch))
        story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#d1d5db')))
        story.append(Spacer(1, 0.3*inch))
        
        # Detailed Findings
        story.append(Paragraph("Detailed Findings", heading_style))
        story.append(Spacer(1, 0.1*inch))
        
        for idx, issue in enumerate(findings, 1):
            severity = issue.get('severity', 'UNKNOWN')
            severity_icon = {
                'CRITICAL': '🔴',
                'HIGH': '🟠',
                'MEDIUM': '🟡',
                'LOW': '🔵'
            }.get(severity, '⚪')
            
            # Vulnerability title
            story.append(Paragraph(
                f"{idx}. {severity_icon} {issue.get('type', 'Unknown Vulnerability')}",
                subheading_style
            ))
            
            # Vulnerability details
            details_data = [
                ['Severity:', severity],
                ['Location:', issue.get('location', 'N/A')],
                ['Description:', issue.get('description', 'No description provided')],
            ]
            
            details_table = Table(details_data, colWidths=[1.2*inch, 4.8*inch])
            details_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(details_table)
            story.append(Spacer(1, 0.1*inch))
            
            # Attack Vector
            payload = issue.get('payload', 'N/A (Heuristic Detection)')
            story.append(Paragraph("<b>Attack Vector (Payload Used):</b>", body_style))
            story.append(Paragraph(f"<font face='Courier'>{payload}</font>", code_style))
            
            # Remediation
            fix_action = issue.get('fix_action', 'Automated Patch applied to neutralize signature.')
            story.append(Paragraph("<b>Remediation Action:</b>", body_style))
            story.append(Paragraph(fix_action, body_style))
            story.append(Spacer(1, 0.1*inch))
            
            # Secure Code Implementation
            story.append(Paragraph("<b>Secure Code Implementation:</b>", body_style))
            secure_code = """# Recommended Secure Pattern
# Ensure inputs are sanitized and parameterized
def secure_function(input_data):
    # Validating input strictly
    if not validate(input_data):
        raise SecurityError("Invalid Input")
    return process(input_data)"""
            story.append(Paragraph(f"<font face='Courier' size='7'>{secure_code}</font>", code_style))
            
            # Add separator between findings
            if idx < len(findings):
                story.append(Spacer(1, 0.2*inch))
                story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor('#e5e7eb')))
                story.append(Spacer(1, 0.2*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(
            "<i>Generated by Ouroboros AI - The Digital Immune System</i>",
            ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
        ))
        
        # Build PDF
        doc.build(story)
        
        return filepath
