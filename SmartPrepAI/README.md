# SmartPrep AI

AI-Based Personalized Exam Preparation Platform

## Recent Enhancements

- 📷 **Image Upload & OCR**: Users can now upload syllabus photos or PDF files. The application attempts to extract text using OCR (via `pytesseract` and `Pillow`) or simple PDF parsing, improving note generation directly from images.
- 💬 **Improved Chat / Follow-up Questions**: The Q&A chat on the notes display page now leverages either context-aware keyword search or the Gemini API, and supports passing notes context to generate more accurate responses. The bug with the incorrect function signature has been fixed.

Make sure to install the additional dependencies listed in `requirements.txt` if you plan to use these new features.
