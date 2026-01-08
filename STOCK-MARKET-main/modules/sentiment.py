try:
    from transformers import pipeline
    import torch
    SENTIMENT_AVAILABLE = True
except ImportError:
    SENTIMENT_AVAILABLE = False
    print("Warning: Transformers or Torch not found. Sentiment analysis will be disabled.")

# Initialize the pipeline globally (lazy loading can be handled in the function or outside)
# We use a distinct function so Streamlit can cache it easily.

def load_sentiment_model():
    """
    Loads the FinBERT model.
    """
    if not SENTIMENT_AVAILABLE:
        return None

    try:
        # standard finbert model
        pipe = pipeline("text-classification", model="ProsusAI/finbert", return_all_scores=True)
        return pipe
    except Exception as e:
        print(f"Error loading FinBERT: {e}")
        return None

def analyze_sentiment(news_items, pipe):
    """
    Analyzes sentiment for a list of news items (dicts with 'title').
    Returns the items with appended sentiment data and an aggregate score.
    """
    if not pipe or not news_items:
        return news_items, 0

    total_score = 0
    count = 0
    
    processed_items = []

    for item in news_items:
        text = item.get("title", "")
        if not text:
            continue
            
        try:
            # FinBERT returns list of dicts: [{'label': 'positive', 'score': 0.9}, ...]
            # We want to map this to a single -1 to 1 score.
            # Label: positive (1), negative (-1), neutral (0)
            
            # Since return_all_scores=True is deprecated in some versions but useful here,
            # let's assume standard output or handle it.
            # Newer transformers might strip return_all_scores, instead use top_k=None
            
            # Using simple call
            result = pipe(text) 
            # Output structure usually: [[{'label': 'positive', 'score': 0.9}, ...]] depending on version
            # Let's handle the default top-1 output often returned by pipeline if not configured otherwise
            
            # Actually, let's stick to the simplest usage which returns the top label
            top_result = result[0] if isinstance(result, list) else result
            
            # FinBERT labels: 'positive', 'negative', 'neutral'
            label = top_result['label'].lower()
            score = top_result['score']
            
            numeric_score = 0
            if label == 'positive':
                numeric_score = score
            elif label == 'negative':
                numeric_score = -score
            else:
                numeric_score = 0 # Neutral
                
            item['sentiment_label'] = label
            item['sentiment_score'] = round(numeric_score, 2)
            item['confidence'] = round(score, 2)
            
            if label != 'neutral':
                total_score += numeric_score
                count += 1
                
            processed_items.append(item)
            
        except Exception as e:
            print(f"Sentiment error: {e}")
            item['sentiment_label'] = "neutral"
            item['sentiment_score'] = 0
            processed_items.append(item)

    # Average sentiment ignoring neutrals (or including? usually specific active sentiment matters)
    # Let's average strict scores
    avg_score = (total_score / count) if count > 0 else 0
    
    return processed_items, round(avg_score, 2)
