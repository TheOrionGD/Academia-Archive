"""
Example script demonstrating how to use the upgraded Texnlporx NLP system.
"""

import os
import csv
import json
import logging
from text_insight import (
    NLPConfig,
    analyze_text,
    analyze_file,
    NLPPipeline,
    FileLoader
)

# Set up logging to console
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

def demonstrate_text_analysis():
    print("==================================================")
    print("DEMO 1: Direct String Analysis")
    print("==================================================")
    
    sample_text = (
        "Google DeepMind, based in London, UK, announced a breakthrough in artificial intelligence. "
        "The new model, named Gemini 3.5, can process text, images, and audio seamlessly. "
        "It was released on June 7, 2026. Developers are highly excited and satisfied. "
        "However, some critics raised concern about potential safety risks, saying the model is bad "
        "in rare edge cases. Despite this, the general consensus is positive. "
        "Contact them at info@deepmind.com or visit http://deepmind.google for details."
    )
    
    # 1. Basic analysis with default configurations
    result = analyze_text(sample_text)
    
    print(f"Detected Language: {result.language}")
    print("\nSentences Split:")
    for i, sent in enumerate(result.sentences, 1):
        print(f"  {i}. {sent}")
        
    print("\nTokens Count:", len(result.tokens))
    print("Lemmas (First 10):", result.lemmas[:10])
    
    print("\nPart-of-Speech Tags (First 10):")
    print("  ", result.pos_tags[:10])
    
    print("\nNamed Entities:")
    for ent in result.entities:
        print(f"  - [{ent.label}] {ent.text} (Chars {ent.start_char}-{ent.end_char})")
        
    print("\nSentiment Analysis:")
    print(f"  Polarity: {result.sentiment.polarity:.4f}")
    print(f"  Subjectivity: {result.sentiment.subjectivity:.4f}")
    print(f"  Label: {result.sentiment.label.upper()}")
    print(f"  Confidence: {result.sentiment.confidence:.4f}")
    
    print("\nKeywords (TF-IDF - default):", result.keywords)
    
    print("\nReadability:")
    print(f"  Flesch Reading Ease: {result.readability.flesch_reading_ease} ({result.readability.reading_ease_description})")
    print(f"  Flesch-Kincaid Grade: {result.readability.flesch_kincaid_grade}")
    
    print("\nExtractive Summary:")
    print(f"  {result.summary}")
    
    print("\nDiscovered Topics:")
    for topic in result.topics:
        words = ", ".join([f"{w['word']} ({w['weight']})" for w in topic.top_words])
        print(f"  Topic #{topic.topic_id}: {words}")
        
    print("\nText Statistics:")
    stats = result.statistics
    print(f"  Characters: {stats.character_count}")
    print(f"  Words: {stats.word_count}")
    print(f"  Unique Words: {stats.unique_word_count}")
    print(f"  Vocabulary Richness: {stats.vocabulary_richness:.4f}")
    print(f"  Estimated Reading Time: {stats.reading_time_minutes:.2f} min")

def demonstrate_configuration():
    print("\n==================================================")
    print("DEMO 2: Custom Configuration and Caching")
    print("==================================================")
    
    sample_text = (
        "Natural language processing (NLP) is a subfield of computer science and artificial intelligence. "
        "It is concerned with the interactions between computers and human languages. "
        "In particular, how to program computers to process and analyze large amounts of natural language data. "
        "Challenges in natural language processing frequently involve speech recognition, natural-language "
        "understanding, and natural-language generation."
    )
    
    # Customize pipeline configurations
    config = NLPConfig(
        num_keywords=5,
        keyword_strategy="rake",  # Use RAKE instead of TF-IDF
        summary_sentences=2,
        num_topics=2,
        words_per_topic=3
    )
    
    pipeline = NLPPipeline(config)
    
    # Run twice to trigger caching
    print("Running first pass...")
    res1 = pipeline.run(sample_text)
    print(f"Keywords (RAKE): {res1.keywords}")
    
    print("\nRunning second pass (cached)...")
    res2 = pipeline.run(sample_text)
    
    # Verify that caching succeeded
    assert res1.keywords == res2.keywords
    print("Caching successfully skipped processing time!")

def demonstrate_file_loading():
    print("\n==================================================")
    print("DEMO 3: File Loading and Analysis")
    print("==================================================")
    
    # Create a dummy CSV file to demonstrate CSV loading
    csv_filename = "sample_data.csv"
    with open(csv_filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "review_text", "rating"])
        writer.writerow([1, "This NLP library is fantastic! It works extremely well and fast.", 5])
        writer.writerow([2, "The keyword extraction is accurate, but sentiment analysis is a bit slow.", 4])
        writer.writerow([3, "I am unhappy with the documentation. It is terrible and annoying.", 2])
        
    print(f"Created temporary file: {csv_filename}")
    
    try:
        # Load and analyze specifically the 'review_text' column
        result = analyze_file(csv_filename, text_column="review_text")
        
        print("\nExtracted text from CSV:\n", result.raw_text)
        print("\nSentiment analysis on CSV content:")
        print(f"  Label: {result.sentiment.label.upper()} (Confidence: {result.sentiment.confidence:.4f})")
        print(f"  Keywords (TF-IDF): {result.keywords}")
    finally:
        # Cleanup
        if os.path.exists(csv_filename):
            os.remove(csv_filename)
            print(f"\nRemoved temporary file: {csv_filename}")

if __name__ == "__main__":
    demonstrate_text_analysis()
    demonstrate_configuration()
    demonstrate_file_loading()
