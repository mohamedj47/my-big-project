import pandas as pd
import numpy as np
import logging

# Configure logging
logger = logging.getLogger(__name__)

def calculate_indicators(df):
    """
    حساب المؤشرات الفنية (RSI, MACD, Bollinger, EMA7, EMA25)
    Args:
        df (DataFrame): يحتوي على أعمدة الأسعار (close)
    Returns:
        DataFrame: مع المؤشرات
    """
    # EMA 7 + EMA 25
    df['EMA7'] = df['close'].ewm(span=7, adjust=False).mean()
    df['EMA25'] = df['close'].ewm(span=25, adjust=False).mean()

    # RSI
    delta = df['close'].diff()
    gain = np.where(delta > 0, delta, 0)
    loss = np.where(delta < 0, -delta, 0)
    avg_gain = pd.Series(gain).rolling(window=14).mean()
    avg_loss = pd.Series(loss).rolling(window=14).mean()
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = df['close'].ewm(span=12, adjust=False).mean()
    ema26 = df['close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = ema12 - ema26
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_Histogram'] = df['MACD'] - df['Signal']

    # Bollinger Bands
    df['MiddleBand'] = df['close'].rolling(window=20).mean()
    df['StdDev'] = df['close'].rolling(window=20).std()
    df['UpperBand'] = df['MiddleBand'] + (df['StdDev'] * 2)
    df['LowerBand'] = df['MiddleBand'] - (df['StdDev'] * 2)

    return df

def calculate_rsi_signal(rsi_value):
    """
    حساب إشارة RSI مع مستوى الثقة
    Args:
        rsi_value (float): قيمة RSI
    Returns:
        dict: الإشارة ومستوى الثقة
    """
    try:
        if pd.isna(rsi_value):
            return {"signal": "NEUTRAL", "confidence": 0, "error": "RSI value is NaN"}
        
        # استخدام عتبات أكثر حساسية مثل النسخة المتقدمة
        if rsi_value < 45:
            signal = "BUY"
            # كلما انخفض RSI، زادت الثقة
            confidence = min(100, max(30, (45 - rsi_value) * 2.5))
        elif rsi_value > 55:
            signal = "SELL" 
            # كلما ارتفع RSI، زادت الثقة
            confidence = min(100, max(30, (rsi_value - 55) * 2.5))
        else:
            # منطقة محايدة ضيقة (45-55) للحصول على إشارات أكثر قابلية للتنفيذ
            signal = "NEUTRAL"
            confidence = 25
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "value": round(rsi_value, 2)
        }
    except Exception as e:
        logger.error(f"Error calculating RSI signal: {str(e)}")
        return {"signal": "NEUTRAL", "confidence": 0, "error": f"Failed to calculate RSI signal: {str(e)}"}

def calculate_macd_signal(df):
    """
    حساب إشارة MACD مع مستوى الثقة
    Args:
        df (DataFrame): البيانات مع MACD والSignal
    Returns:
        dict: الإشارة ومستوى الثقة
    """
    try:
        latest = df.iloc[-1]
        macd_value = latest['MACD']
        signal_value = latest['Signal']
        histogram = latest['MACD_Histogram']
        
        if pd.isna(macd_value) or pd.isna(signal_value):
            return {"signal": "NEUTRAL", "confidence": 0, "error": "MACD values are NaN"}
        
        # حساب الفرق بين خط MACD وخط الإشارة
        macd_diff = macd_value - signal_value
        
        if abs(macd_diff) > 0.0001:  # عتبة حساسة أكثر
            if macd_diff > 0:
                signal = "BUY"
                # حساب الثقة بناءً على المسافة
                all_macd = df['MACD'].dropna()
                all_signal = df['Signal'].dropna()
                if len(all_macd) > 0 and len(all_signal) > 0:
                    max_distance = max(abs(all_macd - all_signal))
                    if max_distance > 0:
                        distance = abs(macd_diff)
                        confidence = min(100, max(40, (distance / max_distance) * 150))
                    else:
                        confidence = 50
                else:
                    confidence = 50
                
                # زيادة الثقة إذا كان الهيستوجرام يتزايد
                if len(df) > 1:
                    prev_histogram = df.iloc[-2]['MACD_Histogram']
                    if not pd.isna(prev_histogram) and histogram > prev_histogram:
                        confidence = min(100, confidence * 1.3)
            else:
                signal = "SELL"
                # نفس منطق الثقة للبيع
                all_macd = df['MACD'].dropna()
                all_signal = df['Signal'].dropna()
                if len(all_macd) > 0 and len(all_signal) > 0:
                    max_distance = max(abs(all_macd - all_signal))
                    if max_distance > 0:
                        distance = abs(macd_diff)
                        confidence = min(100, max(40, (distance / max_distance) * 150))
                    else:
                        confidence = 50
                else:
                    confidence = 50
                
                # زيادة الثقة إذا كان الهيستوجرام يتناقص
                if len(df) > 1:
                    prev_histogram = df.iloc[-2]['MACD_Histogram']
                    if not pd.isna(prev_histogram) and histogram < prev_histogram:
                        confidence = min(100, confidence * 1.3)
        else:
            signal = "NEUTRAL"
            confidence = 30
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "value": round(macd_value, 4),
            "signal_line": round(signal_value, 4),
            "histogram": round(histogram, 4)
        }
    except Exception as e:
        logger.error(f"Error calculating MACD signal: {str(e)}")
        return {"signal": "NEUTRAL", "confidence": 0, "error": f"Failed to calculate MACD signal: {str(e)}"}

def calculate_bollinger_signal(df):
    """
    حساب إشارة Bollinger Bands مع مستوى الثقة
    Args:
        df (DataFrame): البيانات مع Bollinger Bands
    Returns:
        dict: الإشارة ومستوى الثقة
    """
    try:
        latest = df.iloc[-1]
        current_price = latest['close']
        upper_band = latest['UpperBand']
        lower_band = latest['LowerBand']
        middle_band = latest['MiddleBand']
        
        if pd.isna(current_price) or pd.isna(upper_band) or pd.isna(lower_band):
            return {"signal": "NEUTRAL", "confidence": 0, "error": "Bollinger Bands values are NaN"}
        
        band_width = upper_band - lower_band
        
        if current_price <= lower_band:
            signal = "BUY"
            # حساب الثقة بناءً على المسافة تحت النطاق السفلي
            distance_below = lower_band - current_price
            confidence = min(100, (distance_below / (band_width * 0.1)) * 100)
        elif current_price >= upper_band:
            signal = "SELL"
            # حساب الثقة بناءً على المسافة فوق النطاق العلوي
            distance_above = current_price - upper_band
            confidence = min(100, (distance_above / (band_width * 0.1)) * 100)
        else:
            # السعر بين النطاقات
            # حساب الموقع داخل النطاقات (0 = النطاق السفلي، 1 = النطاق العلوي)
            if band_width > 0:
                position = (current_price - lower_band) / band_width
                
                if position < 0.35:  # عتبة سفلية أكثر عدوانية
                    signal = "BUY"
                    confidence = min(100, max(40, (0.35 - position) * 300))
                elif position > 0.65:  # عتبة علوية أكثر عدوانية
                    signal = "SELL"
                    confidence = min(100, max(40, (position - 0.65) * 300))
                else:
                    # منطقة محايدة أضيق
                    signal = "NEUTRAL"
                    confidence = 25
            else:
                signal = "NEUTRAL"
                confidence = 25
        
        # حساب النسبة المئوية للموقع في النطاق
        percent_b = ((current_price - lower_band) / band_width * 100) if band_width > 0 else 50
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "upper_band": round(upper_band, 2),
            "middle_band": round(middle_band, 2),
            "lower_band": round(lower_band, 2),
            "percent_b": round(percent_b, 2),
            "band_width": round(band_width, 2)
        }
    except Exception as e:
        logger.error(f"Error calculating Bollinger Bands signal: {str(e)}")
        return {"signal": "NEUTRAL", "confidence": 0, "error": f"Failed to calculate Bollinger Bands signal: {str(e)}"}

def calculate_ema_signal(df):
    """
    حساب إشارة EMA مع مستوى الثقة
    Args:
        df (DataFrame): البيانات مع EMA7 و EMA25
    Returns:
        dict: الإشارة ومستوى الثقة
    """
    try:
        latest = df.iloc[-1]
        ema7 = latest['EMA7']
        ema25 = latest['EMA25']
        
        if pd.isna(ema7) or pd.isna(ema25):
            return {"signal": "NEUTRAL", "confidence": 0, "error": "EMA values are NaN"}
        
        # حساب الفرق النسبي بين EMAs
        ema_diff = ema7 - ema25
        ema_diff_percent = (ema_diff / ema25) * 100 if ema25 != 0 else 0
        
        if ema7 > ema25:
            signal = "BUY"
            # كلما زاد الفرق، زادت الثقة
            confidence = min(100, max(30, abs(ema_diff_percent) * 50))
        elif ema7 < ema25:
            signal = "SELL"
            # كلما زاد الفرق، زادت الثقة
            confidence = min(100, max(30, abs(ema_diff_percent) * 50))
        else:
            signal = "NEUTRAL"
            confidence = 25
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "ema7": round(ema7, 2),
            "ema25": round(ema25, 2),
            "difference": round(ema_diff, 2),
            "difference_percent": round(ema_diff_percent, 2)
        }
    except Exception as e:
        logger.error(f"Error calculating EMA signal: {str(e)}")
        return {"signal": "NEUTRAL", "confidence": 0, "error": f"Failed to calculate EMA signal: {str(e)}"}

def generate_combined_signal(df):
    """
    يولد إشارة تداول مُجمَّعة مع نظام الأوزان ومستوى الثقة
    Args:
        df (DataFrame): البيانات مع جميع المؤشرات
    Returns:
        dict: الإشارة المُجمَّعة ومستوى الثقة والتفاصيل
    """
    try:
        latest = df.iloc[-1]
        
        # حساب إشارات المؤشرات الفردية مع مستويات الثقة
        rsi_signal = calculate_rsi_signal(latest['RSI'])
        macd_signal = calculate_macd_signal(df)
        bollinger_signal = calculate_bollinger_signal(df)
        ema_signal = calculate_ema_signal(df)
        
        # التحقق من وجود أخطاء في أي مؤشر
        if ("error" in rsi_signal or "error" in macd_signal or 
            "error" in bollinger_signal or "error" in ema_signal):
            return {
                "signal": "NEUTRAL",
                "confidence": 0,
                "strength": "WEAK",
                "details": {
                    "rsi": rsi_signal,
                    "macd": macd_signal,
                    "bollinger": bollinger_signal,
                    "ema": ema_signal
                },
                "error": "One or more indicators could not be calculated"
            }
        
        # تجميع الإشارات
        signals = [rsi_signal["signal"], macd_signal["signal"], 
                  bollinger_signal["signal"], ema_signal["signal"]]
        
        # تحديد الأوزان للمؤشرات
        # RSI: 25%, MACD: 35%, Bollinger: 25%, EMA: 15%
        weights = {
            "rsi": 0.25,
            "macd": 0.35,
            "bollinger": 0.25,
            "ema": 0.15
        }
        
        # عد إشارات الشراء والبيع
        buy_count = signals.count("BUY")
        sell_count = signals.count("SELL")
        neutral_count = signals.count("NEUTRAL")
        
        # تحديد الإشارة النهائية - تفضيل العمل على الحياد
        if buy_count >= sell_count and buy_count > 0:
            signal = "BUY"
            # حساب الثقة المُجمَّعة للإشارات الإيجابية فقط
            confidences = []
            signal_weights = []
            
            if rsi_signal["signal"] == "BUY":
                confidences.append(rsi_signal["confidence"])
                signal_weights.append(weights["rsi"])
            
            if macd_signal["signal"] == "BUY":
                confidences.append(macd_signal["confidence"])
                signal_weights.append(weights["macd"])
            
            if bollinger_signal["signal"] == "BUY":
                confidences.append(bollinger_signal["confidence"])
                signal_weights.append(weights["bollinger"])
            
            if ema_signal["signal"] == "BUY":
                confidences.append(ema_signal["confidence"])
                signal_weights.append(weights["ema"])
            
            # تطبيع الأوزان
            sum_weights = sum(signal_weights)
            if sum_weights > 0:
                normalized_weights = [w / sum_weights for w in signal_weights]
                confidence = sum(c * w for c, w in zip(confidences, normalized_weights))
            else:
                confidence = 50
            
            # تعديل الثقة بناءً على الاتفاق بين المؤشرات
            confidence = confidence * (1 + 0.2 * (buy_count - 1))
            
        elif sell_count > buy_count or (sell_count == buy_count and sell_count > 0):
            signal = "SELL"
            # حساب الثقة المُجمَّعة للإشارات السلبية فقط
            confidences = []
            signal_weights = []
            
            if rsi_signal["signal"] == "SELL":
                confidences.append(rsi_signal["confidence"])
                signal_weights.append(weights["rsi"])
            
            if macd_signal["signal"] == "SELL":
                confidences.append(macd_signal["confidence"])
                signal_weights.append(weights["macd"])
            
            if bollinger_signal["signal"] == "SELL":
                confidences.append(bollinger_signal["confidence"])
                signal_weights.append(weights["bollinger"])
            
            if ema_signal["signal"] == "SELL":
                confidences.append(ema_signal["confidence"])
                signal_weights.append(weights["ema"])
            
            # تطبيع الأوزان
            sum_weights = sum(signal_weights)
            if sum_weights > 0:
                normalized_weights = [w / sum_weights for w in signal_weights]
                confidence = sum(c * w for c, w in zip(confidences, normalized_weights))
            else:
                confidence = 50
            
            # تعديل الثقة بناءً على الاتفاق بين المؤشرات
            confidence = confidence * (1 + 0.2 * (sell_count - 1))
            
        else:
            # إشارات متساوية أو جميعها محايدة
            signal = "NEUTRAL"
            confidence = 50
        
        # التأكد من أن الثقة في النطاق الصحيح
        confidence = min(100, max(0, confidence))
        
        # تحديد قوة الإشارة
        if confidence >= 80:
            strength = "STRONG"
        elif confidence >= 60:
            strength = "MODERATE"
        else:
            strength = "WEAK"
        
        # التحقق من الإجماع
        is_unanimous = (buy_count == 4 and signal == "BUY") or (sell_count == 4 and signal == "SELL")
        
        # تحديد ما إذا كان يجب تشغيل التنبيه الصوتي
        play_audio = signal != "NEUTRAL" and confidence >= 80
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "strength": strength,
            "unanimous": is_unanimous,
            "play_audio": play_audio,
            "signal_counts": {
                "buy": buy_count,
                "sell": sell_count,
                "neutral": neutral_count
            },
            "details": {
                "rsi": rsi_signal,
                "macd": macd_signal,
                "bollinger": bollinger_signal,
                "ema": ema_signal
            },
            "weights": weights
        }
    
    except Exception as e:
        logger.error(f"Error generating combined signal: {str(e)}")
        return {
            "signal": "NEUTRAL",
            "confidence": 0,
            "strength": "WEAK",
            "error": f"Failed to generate combined signal: {str(e)}"
        }

def generate_signal(df):
    """
    الدالة الرئيسية لتوليد الإشارة (للتوافق مع الكود الأصلي)
    Args:
        df (DataFrame): البيانات مع المؤشرات
    Returns:
        dict: الإشارة مع التفاصيل الكاملة
    """
    return generate_combined_signal(df)

# دالة اختبار
def test_enhanced_indicators():
    """
    دالة لاختبار المؤشرات المحسنة
    """
    # إنشاء بيانات اختبار
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    prices = 100 + np.cumsum(np.random.randn(100) * 0.5)
    
    df = pd.DataFrame({
        'date': dates,
        'close': prices
    })
    
    # حساب المؤشرات
    df = calculate_indicators(df)
    
    # توليد الإشارة
    result = generate_signal(df)
    
    print("=== نتائج اختبار المؤشرات المحسنة ===")
    print(f"الإشارة: {result['signal']}")
    print(f"مستوى الثقة: {result['confidence']}%")
    print(f"قوة الإشارة: {result['strength']}")
    print(f"إجماع المؤشرات: {result['unanimous']}")
    print(f"تنبيه صوتي: {result['play_audio']}")
    print("\nتفاصيل المؤشرات:")
    for indicator, details in result['details'].items():
        print(f"  {indicator.upper()}: {details['signal']} (ثقة: {details['confidence']}%)")
    
    return result

if __name__ == "__main__":
    # تشغيل الاختبار
    test_enhanced_indicators()