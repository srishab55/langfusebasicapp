#!/usr/bin/env python3
"""
Langfuse SDK v4 (4.7.1) - Correct tracing examples
"""

import os
from dotenv import load_dotenv
from langfuse import get_client, observe, propagate_attributes

# Load environment variables from .env
## new comment
load_dotenv()

# Initialize Langfuse client (v4.7.1 compatible)
langfuse = get_client()


def test_context_manager_trace():
    """Test trace logging using context manager (recommended)"""
    print("\n=== Testing Context Manager Approach ===")
    print("Creating a trace with nested span and generation...")
    
    # Create a root span (becomes the trace) using context manager
    with langfuse.start_as_current_observation(
        as_type="span",
        name="test_trace",
        input={"user_id": "user_123"},
        metadata={
            "environment": "test",
            "version": "1.0"
        }
    ) as root_span:
        print(f"✓ Created root span (trace) with ID: {root_span.id}")
        
        # Create a nested span
        with langfuse.start_as_current_observation(
            as_type="span",
            name="test_span",
            input={"query": "What is Langfuse?"}
        ) as span:
            print(f"✓ Created nested span with ID: {span.id}")
            
            span.update(
                output={"response": "Langfuse is an open-source LLM observability platform"}
            )
            print("✓ Updated nested span output")
        
        # Create a nested generation (LLM call)
        with langfuse.start_as_current_observation(
            as_type="generation",
            name="llm_call",
            model="gpt-4o",
            input={"prompt": "Explain Langfuse"}
        ) as generation:
            print(f"✓ Created generation (LLM call) with ID: {generation.id}")
            
            generation.update(
                output="Langfuse provides AI observability...",
                usage_details={
                    "input_tokens": 50,
                    "output_tokens": 75
                }
            )
            print("✓ Updated generation with LLM output and token usage")
            
            # Score the generation
            generation.score(
                name="relevance",
                value=0.92,
                comment="Very relevant response"
            )
            print("✓ Scored generation: relevance=0.92")
        
        # Update root span
        root_span.update(
            output={"status": "success", "traces_created": 2}
        )
        print("✓ Updated root span output")
    
    print("✓ Trace completed and context manager closed")


def test_manual_observations():
    """Test manual observation creation with full control"""
    print("\n=== Testing Manual Observations ===")
    print("Creating observations without context manager...")
    
    # Create a root span manually
    root_span = langfuse.start_observation(
        name="manual_trace",
        as_type="span",
        input={"source": "manual"}
    )
    print(f"✓ Created root span manually with ID: {root_span.id}")
    
    # Create a child span manually
    child_span = root_span.start_observation(
        name="child_span",
        as_type="span",
        input={"data": "test"}
    )
    print(f"✓ Created child span with ID: {child_span.id}")
    
    child_span.update(output={"result": "processed"})
    child_span.end()
    print("✓ Updated and ended child span")
    
    # Create a generation child
    generation = root_span.start_observation(
        name="model_call",
        as_type="generation",
        input={"model_input": "test"},
        model="gpt-3.5-turbo"
    )
    print(f"✓ Created generation child with ID: {generation.id}")
    
    generation.update(
        output={"model_output": "response"},
        usage_details={"input_tokens": 20, "output_tokens": 30}
    )
    generation.end()
    print("✓ Updated and ended generation")
    
    root_span.update(output={"manual_trace": "complete"})
    root_span.end()
    print("✓ Updated and ended root span")


@observe(name="data_processing", as_type="span")
def process_data_decorator(data):
    """Example of using decorator for automatic tracing"""
    print(f"  Processing data: {data}")
    return {"processed": data, "count": len(data)}


@observe(name="llm_generation", as_type="generation")
def generate_text_decorator(prompt):
    """Example of tracing LLM call with decorator"""
    print(f"  Generating text for prompt: {prompt}")
    return f"Generated response to: {prompt}"


def test_decorator_approach():
    """Test trace logging using decorators"""
    print("\n=== Testing Decorator Approach ===")
    print("Using @observe decorators for automatic tracing...")
    
    result = process_data_decorator([1, 2, 3, 4, 5])
    print(f"✓ Data processing result: {result}")
    
    response = generate_text_decorator("Explain quantum computing")
    print(f"✓ Generated response: {response}")


def test_trace_with_attributes():
    """Test trace with propagated attributes"""
    print("\n=== Testing Trace with Propagated Attributes ===")
    print("Creating trace with user, session, and metadata propagation...")
    
    with propagate_attributes(
        user_id="user_123",
        session_id="session_abc",
        metadata={"feature_flag": "new_ux"},
        version="1.0"
    ):
        with langfuse.start_as_current_observation(
            as_type="span",
            name="user_workflow"
        ) as workflow:
            
            with langfuse.start_as_current_observation(
                as_type="generation",
                name="workflow_generation",
                model="gpt-4o"
            ) as gen:
                gen.update(output="Result with propagated attributes")
            
            workflow.update(output="Workflow complete")
    
    print("✓ Created trace with propagated attributes")


def test_score_logging():
    """Test score logging on generations"""
    print("\n=== Testing Score Logging ===")
    print("Creating generation and scoring it...")
    
    with langfuse.start_as_current_observation(
        as_type="generation",
        name="scored_generation",
        model="gpt-4o",
        input={"prompt": "Is this response accurate?"}
    ) as generation:
        generation.update(
            output="Yes, this response is accurate and helpful"
        )
        
        # Score the generation
        generation.score(
            name="accuracy",
            value=0.95,
            comment="Very accurate response"
        )
        
        generation.score(
            name="helpfulness",
            value=0.88,
            comment="Helpful for the user"
        )
    
    print("✓ Created generation with multiple scores")


def main():
    """Run all tests"""
    print("=" * 70)
    print("Langfuse Python SDK v4.7.1 - Tracing Examples")
    print("=" * 70)
    print(f"Base URL: {os.getenv('LANGFUSE_BASE_URL')}")
    print()
    
    try:
        # Run all test functions
        test_context_manager_trace()
        test_manual_observations()
        test_decorator_approach()
        test_trace_with_attributes()
        test_score_logging()
        
        print("\n" + "=" * 70)
        print("✓ All tests completed successfully!")
        print("=" * 70)
        print("\nVerify the traces in your Langfuse dashboard.")
        print("Check the following observation types:")
        print("  • Spans (generic operations)")
        print("  • Generations (LLM calls with model name)")
        print("  • Scores (relevance, accuracy, helpfulness)")
        
        # IMPORTANT: Flush all pending data to Langfuse
        print("\nFlushing remaining events...")
        langfuse.flush()
        print("✓ All events flushed to Langfuse")
        
    except Exception as e:
        print(f"\n✗ Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()

