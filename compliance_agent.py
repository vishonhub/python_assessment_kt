from crewai import Agent, Task, Crew
import spacy
import language_tool_python
import openai
import os

class ComplianceAgent:
    def __init__(self):
        self.tool = language_tool_python.LanguageTool('en-US')
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
        
        self.grammar_agent = Agent(
            role='Grammar Checker',
            goal='Check documents for grammar and writing compliance',
            backstory='Expert at identifying grammar issues and writing problems',
            allow_delegation=False
        )
    
    def check_grammar(self, text):
        errors = self.tool.check(text)
        issues = []
        for error in errors:
            issues.append({
                'type': 'grammar',
                'message': error.message,
                'context': error.context,
                'offset': error.offset,
                'length': error.errorLength
            })
        return issues
    
    def check_sentence_structure(self, text):
        if not self.nlp:
            return []
        
        doc = self.nlp(text)
        issues = []
        
        for sent in doc.sents:
            if len(sent.text.split()) > 25:
                issues.append({
                    'type': 'sentence_length',
                    'message': 'Sentence may be too long for clarity',
                    'context': sent.text[:100] + '...',
                    'offset': sent.start_char,
                    'length': len(sent.text)
                })
        
        return issues
    
    def analyze_document(self, text):
        grammar_issues = self.check_grammar(text)
        structure_issues = self.check_sentence_structure(text)
        
        all_issues = grammar_issues + structure_issues
        
        report = {
            'total_issues': len(all_issues),
            'grammar_issues': len(grammar_issues),
            'structure_issues': len(structure_issues),
            'issues': all_issues,
            'compliance_score': max(0, 100 - (len(all_issues) * 5))
        }
        
        return report
    
    def fix_document(self, text):
        fixed_text = text
        
        try:
            errors = self.tool.check(text)
            for error in reversed(errors):
                if error.replacements:
                    start = error.offset
                    end = error.offset + error.errorLength
                    fixed_text = fixed_text[:start] + error.replacements[0] + fixed_text[end:]
        except Exception as e:
            pass
        
        return fixed_text
