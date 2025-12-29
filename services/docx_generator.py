"""
DOCX Generator Service
Creates professionally formatted Word documents from transcription results.
"""

import os
from datetime import datetime
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE


def generate_docx(
    transcription_result: dict,
    output_path: str,
    include_timestamps: bool = True,
    source_filename: str = None
) -> str:
    """
    Generate a Word document from transcription result.
    
    Args:
        transcription_result: Result from transcribe_audio()
        output_path: Path to save the DOCX file
        include_timestamps: Whether to include timestamps per segment
        source_filename: Original audio filename for metadata
    
    Returns:
        Path to the generated DOCX file
    """
    doc = Document()
    
    # Document properties
    core_props = doc.core_properties
    core_props.author = "Speak-to-DOCX"
    core_props.title = f"Transcription - {source_filename or 'Audio'}"
    core_props.created = datetime.now()
    
    # Title
    title = doc.add_heading("Ses Kaydı Transkripsiyonu", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Metadata section
    meta_para = doc.add_paragraph()
    meta_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    meta_run = meta_para.add_run(f"Oluşturulma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    meta_run.font.size = Pt(10)
    meta_run.font.color.rgb = RGBColor(128, 128, 128)
    
    if source_filename:
        meta_para.add_run("\n")
        source_run = meta_para.add_run(f"Kaynak Dosya: {source_filename}")
        source_run.font.size = Pt(10)
        source_run.font.color.rgb = RGBColor(128, 128, 128)
    
    # Detected language
    language = transcription_result.get("language", "unknown")
    language_names = {
        "tr": "Türkçe",
        "en": "İngilizce",
        "de": "Almanca",
        "fr": "Fransızca",
        "es": "İspanyolca",
        "unknown": "Bilinmiyor"
    }
    lang_display = language_names.get(language, language.upper())
    
    meta_para.add_run("\n")
    lang_run = meta_para.add_run(f"Tespit Edilen Dil: {lang_display}")
    lang_run.font.size = Pt(10)
    lang_run.font.color.rgb = RGBColor(128, 128, 128)
    
    # Separator
    doc.add_paragraph()
    
    # Add horizontal line
    separator = doc.add_paragraph()
    separator.add_run("─" * 60)
    separator.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    # Transcription content
    segments = transcription_result.get("segments", [])
    
    if include_timestamps and segments:
        # Add each segment with timestamp
        for segment in segments:
            para = doc.add_paragraph()
            
            # Timestamp
            timestamp_run = para.add_run(f"[{segment['start_formatted']}] ")
            timestamp_run.font.size = Pt(9)
            timestamp_run.font.color.rgb = RGBColor(100, 100, 180)
            timestamp_run.font.bold = True
            
            # Text
            text_run = para.add_run(segment["text"])
            text_run.font.size = Pt(11)
            
            # Paragraph spacing
            para.paragraph_format.space_after = Pt(6)
    else:
        # Add full text without timestamps
        full_text = transcription_result.get("text", "")
        para = doc.add_paragraph(full_text)
        para.paragraph_format.line_spacing = 1.5
    
    # Footer separator
    doc.add_paragraph()
    footer_sep = doc.add_paragraph()
    footer_sep.add_run("─" * 60)
    footer_sep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Footer
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("Speak-to-DOCX ile oluşturuldu | OpenAI Whisper")
    footer_run.font.size = Pt(8)
    footer_run.font.color.rgb = RGBColor(150, 150, 150)
    footer_run.font.italic = True
    
    # Save document
    doc.save(output_path)
    
    return output_path
