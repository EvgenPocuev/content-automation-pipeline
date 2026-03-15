"""
REST API server for integration with n8n and other workflow automation systems.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from main import ContentAutomation
from loguru import logger

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for n8n

# Global automation instance
automation = None
automation_config_path = None

def get_automation(config_path: str = 'config.yaml'):
    """Get or create ContentAutomation instance."""
    global automation, automation_config_path
    if automation is None or automation_config_path != config_path:
        automation = ContentAutomation(config_path=config_path)
        automation_config_path = config_path
    return automation

@app.route('/health', methods=['GET'])
def health_check():
    """Service health check."""
    return jsonify({
        'status': 'ok',
        'service': 'Content Automation API'
    })

@app.route('/api/run', methods=['POST'])
def run_automation():
    """
    Run content automation.
    
    Body (JSON):
    {
        "niche": "optional niche filter",
        "config_path": "optional path to config.yaml"
    }
    """
    try:
        data = request.get_json(silent=True) or {}
        niche_filter = data.get('niche')
        config_path = data.get('config_path', 'config.yaml')
        
        auto = get_automation(config_path=config_path)
        
        # Run automation
        auto.run(niche_filter=niche_filter)
        
        return jsonify({
            'status': 'success',
            'message': 'Automation completed successfully'
        })
    
    except Exception as e:
        logger.error(f"Error running automation: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/parse', methods=['POST'])
def parse_content():
    """
    Parse content from sources.
    
    Body (JSON):
    {
        "niche": "niche name",
        "keywords": ["keyword1", "keyword2"],
        "sources": ["linkedin", "reddit"],
        "max_results": 10
    }
    """
    try:
        data = request.get_json(silent=True) or {}
        
        niche = data.get('niche', '')
        keywords = data.get('keywords', [])
        sources = data.get('sources', ['linkedin', 'reddit', 'rss', 'youtube'])
        max_results = data.get('max_results', 50)
        config_path = data.get('config_path', 'config.yaml')
        
        auto = get_automation(config_path=config_path)
        
        # Parse content
        niche_dict = {
            'niche': niche,
            'keywords': keywords,
            'sources': sources
        }
        
        content = auto.parse_content_for_niche(niche_dict)
        
        return jsonify({
            'status': 'success',
            'content_count': len(content),
            'content': content[:max_results]
        })
    
    except Exception as e:
        logger.error(f"Error parsing content: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/generate', methods=['POST'])
def generate_content():
    """
    Generate content from source material.
    
    Body (JSON):
    {
        "content": {
            "title": "...",
            "content": "...",
            "url": "..."
        },
        "content_types": ["blog_post", "video_script"]
    }
    """
    try:
        data = request.get_json(silent=True) or {}
        
        content = data.get('content')
        content_types = data.get('content_types', ['blog_post'])
        config_path = data.get('config_path', 'config.yaml')
        
        if not content:
            return jsonify({
                'status': 'error',
                'message': 'Content is required'
            }), 400
        
        auto = get_automation(config_path=config_path)
        
        # Generate content
        generated = auto.generate_content([content], content_types=content_types)
        
        return jsonify({
            'status': 'success',
            'generated_content': generated[0] if generated else None
        })
    
    except Exception as e:
        logger.error(f"Error generating content: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/niches', methods=['GET'])
def get_niches():
    """Get list of niches from Google Sheets or local config."""
    try:
        config_path = request.args.get('config_path', 'config.yaml')
        auto = get_automation(config_path=config_path)
        niches = auto.get_niches()
        
        return jsonify({
            'status': 'success',
            'niches_count': len(niches),
            'niches': niches
        })
    
    except Exception as e:
        logger.error(f"Error getting niches: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status."""
    try:
        config_path = request.args.get('config_path', 'config.yaml')
        auto = get_automation(config_path=config_path)
        
        return jsonify({
            'status': 'ok',
            'parsers_count': len(auto.parsers),
            'claude_available': auto.claude_generator is not None,
            'sheets_configured': auto.sheets_service.is_ready
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.getenv('API_PORT', 5000))
    host = os.getenv('API_HOST', '0.0.0.0')
    
    print(f"Starting Content Automation API server on {host}:{port}")
    print(f"Health check: http://{host}:{port}/health")
    print(f"API docs available at /api endpoints")
    
    app.run(host=host, port=port, debug=False)
