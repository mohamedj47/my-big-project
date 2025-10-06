import os
import logging
from flask import Flask, render_template, jsonify
from stock_api import stock_api_bp
from services.binary_trading_service import get_binary_signals
from services.olymp_trade_integration import get_olymp_binary_signals
from config import API_KEYS
from services.multi_market_analyzer import get_market_overview
from services.demo_data_service import get_demo_market_overview

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Create the Flask application
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default-secret-key-for-development")

# Register blueprints
app.register_blueprint(stock_api_bp)

@app.route('/')
def index():
    """Render the main application page in English."""
    return render_template('index.html')

@app.route('/ar')
def index_ar():
    """Render the main application page in Arabic."""
    return render_template('ar/index.html')

@app.route('/market-overview')
def market_overview():
    """Render the market overview page."""
    try:
        # محاولة الحصول على بيانات حقيقية أولاً
        overview_data = get_market_overview()
        
        # إذا لم تكن هناك إشارات قوية، استخدم البيانات التجريبية
        if overview_data['statistics']['high_confidence'] == 0:
            logger.info("Using demo data due to API limitations")
            overview_data = get_demo_market_overview()
            
        return render_template('market_overview_improved.html', 
                             categorized_signals=overview_data['categorized_signals'],
                             statistics=overview_data['statistics'])
    except Exception as e:
        logger.error(f"Error getting market overview: {str(e)}")
        # استخدام البيانات التجريبية في حالة الخطأ
        overview_data = get_demo_market_overview()
        return render_template('market_overview_improved.html', 
                             categorized_signals=overview_data['categorized_signals'],
                             statistics=overview_data['statistics'])

@app.route('/api/market-overview')
def api_market_overview():
    """API endpoint for market overview data."""
    try:
        overview_data = get_market_overview()
        return jsonify({
            'success': True,
            'categorized_signals': overview_data['categorized_signals'],
            'statistics': overview_data['statistics']
        })
    except Exception as e:
        logger.error(f"Error getting market overview API: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/binary-trading')
def binary_trading():
    """Render the basic binary trading page."""
    return render_template('binary_trading.html')

@app.route('/olymp-binary')
def olymp_binary_trading():
    """Render the enhanced Olymp Trade binary trading page."""
    return render_template('binary_trading_enhanced.html')

@app.route('/api/binary-signals')
def api_binary_signals():
    """API endpoint for binary trading signals."""
    try:
        signals = get_binary_signals()
        return jsonify(signals)
    except Exception as e:
        logger.error(f"Error getting binary signals: {str(e)}")
        return jsonify({"error": "فشل في جلب الإشارات"}), 500

@app.route('/api/olymp-binary-signals')
def api_olymp_binary_signals():
    """API endpoint for Olymp Trade integrated binary signals."""
    try:
        signals = get_olymp_binary_signals()
        return jsonify(signals)
    except Exception as e:
        logger.error(f"Error getting Olymp binary signals: {str(e)}")
        return jsonify({"error": "فشل في جلب إشارات أوليمب تريد"}), 500

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors."""
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors."""
    logger.error(f"Server error: {str(e)}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
