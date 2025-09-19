#!/usr/bin/env python3
"""
Streamlit Web UI for Scrypto LLM Code Generation

This provides an interactive web interface for testing LLM-generated Scrypto blueprints.
Users can enter natural language prompts and see compilation/test results in real-time.
"""

import streamlit as st
import sys
import os
import json
import subprocess
from pathlib import Path
import tempfile
import datetime

# Add scripts directory to path for importing auto_gen
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

try:
    from auto_gen import ScryptoLLMGenerator
except ImportError:
    st.error("Could not import ScryptoLLMGenerator. Make sure auto_gen.py is available.")
    st.stop()

def init_session_state():
    """Initialize Streamlit session state variables."""
    if 'generation_history' not in st.session_state:
        st.session_state.generation_history = []
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None

def display_code_with_syntax_highlighting(code: str, language: str = "rust"):
    """Display code with syntax highlighting."""
    st.code(code, language=language)

def display_test_results(result: dict):
    """Display test execution results with proper formatting."""
    if result["success"]:
        st.success("✅ Blueprint compiled and tests passed!")
        
        if result.get("test_output"):
            with st.expander("View Test Output", expanded=False):
                st.code(result["test_output"], language="text")
    else:
        st.error("❌ Blueprint compilation or tests failed")
        
        if result.get("errors"):
            with st.expander("View Error Details", expanded=True):
                for i, error in enumerate(result["errors"], 1):
                    st.text(f"Attempt {i} Error:")
                    st.code(error, language="text")

def check_prerequisites():
    """Check if required tools and dependencies are available."""
    issues = []
    warnings = []
    
    # Check if Gemini API key is available
    if not os.getenv('GEMINI_API_KEY'):
        issues.append("Gemini API key not found. Set GEMINI_API_KEY environment variable.")
    
    # Check if cargo is available (warning, not blocking)
    try:
        result = subprocess.run(["cargo", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            warnings.append("Cargo not found. Install Rust toolchain for full compilation testing.")
    except FileNotFoundError:
        warnings.append("Cargo not found. Install Rust toolchain for full compilation testing.")
    
    # Check if scrypto is available (warning, not blocking)
    try:
        result = subprocess.run(["scrypto", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            warnings.append("Scrypto not found. Install Radix toolchain for full compilation testing.")
    except FileNotFoundError:
        warnings.append("Scrypto not found. Install Radix toolchain for full compilation testing.")
    
    return issues, warnings

def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Scrypto LLM Generator",
        page_icon="🔗",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🔗 Scrypto LLM Code Generator")
    st.markdown("Generate and test Scrypto smart contracts using natural language prompts")
    
    init_session_state()
    
    # Sidebar for configuration and history
    with st.sidebar:
        st.header("Configuration")
        
        # Check prerequisites
        st.subheader("Prerequisites Check")
        issues, warnings = check_prerequisites()
        
        if issues:
            st.error("Setup Issues Found:")
            for issue in issues:
                st.write(f"• {issue}")
            st.warning("Please resolve these issues before proceeding.")
        else:
            st.success("✅ Core prerequisites met!")
            
        if warnings:
            st.warning("Optional Components:")
            for warning in warnings:
                st.write(f"• {warning}")
            st.info("💡 Demo mode will be used (code generation without compilation)")
        
        st.subheader("Generation Settings")
        
        max_retries = st.slider(
            "Max Retries on Failure",
            min_value=0,
            max_value=3,
            value=1,
            help="Number of retry attempts if compilation fails"
        )
        
        model_choice = st.selectbox(
            "Gemini Model",
            ["gemini-1.5-flash", "gemini-1.5-pro"],
            index=0,
            help="Choose the Gemini model for code generation"
        )
        
        # Generation History
        st.subheader("Generation History")
        if st.session_state.generation_history:
            for i, entry in enumerate(reversed(st.session_state.generation_history[-5:]), 1):
                status_icon = "✅" if entry["success"] else "❌"
                st.write(f"{status_icon} {entry['prompt'][:30]}...")
                if st.button(f"Load Result {i}", key=f"load_{len(st.session_state.generation_history)-i}"):
                    st.session_state.current_result = entry
                    st.rerun()
        else:
            st.write("No generation history yet.")
        
        # Clear history button
        if st.button("Clear History"):
            st.session_state.generation_history = []
            st.session_state.current_result = None
            st.rerun()
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("Generate Blueprint")
        
        # Example prompts
        st.subheader("Example Prompts")
        example_prompts = [
            "Create a simple HelloWorld blueprint that stores and returns a greeting",
            "Build an admin-controlled NFT system with minting and burning capabilities",
            "Create a basic token blueprint with transfer and balance checking functionality",
            "Design a simple voting system blueprint where users can vote on proposals",
            "Build a basic marketplace blueprint for buying and selling items"
        ]
        
        selected_example = st.selectbox(
            "Choose an example prompt:",
            ["Custom prompt..."] + example_prompts,
            index=0
        )
        
        # Prompt input
        if selected_example == "Custom prompt...":
            prompt = st.text_area(
                "Enter your blueprint description:",
                height=100,
                placeholder="Describe the Scrypto blueprint you want to generate..."
            )
        else:
            prompt = st.text_area(
                "Blueprint description:",
                value=selected_example,
                height=100
            )
        
        # Generate button
        generate_button = st.button(
            "🚀 Generate & Test Blueprint",
            type="primary",
            disabled=not prompt.strip() or bool(issues)
        )
        
        if generate_button and prompt.strip():
            if issues:
                st.error("Please resolve prerequisite issues first.")
            else:
                # Determine demo mode
                demo_mode = bool(warnings)
                
                if demo_mode:
                    st.info("🔬 Running in demo mode (code generation only)")
                
                with st.spinner("Generating blueprint and running tests..."):
                    try:
                        # Initialize generator
                        generator = ScryptoLLMGenerator()
                        
                        # Generate and test blueprint
                        result = generator.test_blueprint_generation(
                            prompt.strip(),
                            max_retries=max_retries,
                            demo_mode=demo_mode
                        )
                        
                        # Store in session state
                        st.session_state.current_result = result
                        st.session_state.generation_history.append(result)
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error during generation: {str(e)}")
    
    with col2:
        st.header("Results")
        
        if st.session_state.current_result:
            result = st.session_state.current_result
            
            # Display prompt
            st.subheader("Prompt")
            st.write(f"*{result['prompt']}*")
            
            # Display results summary
            st.subheader("Generation Summary")
            col_attempts, col_success = st.columns(2)
            
            with col_attempts:
                st.metric("Attempts", result["attempts"])
            
            with col_success:
                status = "Success" if result["success"] else "Failed"
                st.metric("Status", status)
            
            # Display generated code
            if result.get("final_code"):
                st.subheader("Generated Code")
                display_code_with_syntax_highlighting(result["final_code"])
                
                # Download button for code
                st.download_button(
                    label="📥 Download Code",
                    data=result["final_code"],
                    file_name=f"generated_blueprint_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.rs",
                    mime="text/plain"
                )
            
            # Display test results
            st.subheader("Test Results")
            display_test_results(result)
            
        else:
            st.info("👆 Enter a prompt and click 'Generate & Test Blueprint' to see results here.")
            
            # Show some helpful information
            st.subheader("How It Works")
            st.markdown("""
            1. **Enter a description** of the Scrypto blueprint you want to create
            2. **Click Generate** to have the LLM create the code
            3. **Automatic testing** compiles and runs tests on the generated code
            4. **See results** including any compilation errors and retry attempts
            5. **Download** successful blueprints for further development
            """)
            
            st.subheader("Tips for Better Results")
            st.markdown("""
            - Be specific about the functionality you want
            - Mention if you need specific access controls or admin features
            - Include details about data structures or state you need
            - Consider mentioning testing requirements
            """)
    
    # Footer with additional information
    st.markdown("---")
    col_footer1, col_footer2, col_footer3 = st.columns(3)
    
    with col_footer1:
        st.markdown("**🔗 Scrypto LLM POC**")
        st.markdown("Autonomous smart contract generation")
    
    with col_footer2:
        if st.button("📊 View Raw Results JSON"):
            if st.session_state.current_result:
                st.json(st.session_state.current_result)
    
    with col_footer3:
        st.markdown("**Prerequisites:**")
        st.markdown("- Gemini API Key")
        st.markdown("- Rust + Cargo")
        st.markdown("- Scrypto Toolchain")

if __name__ == "__main__":
    main()