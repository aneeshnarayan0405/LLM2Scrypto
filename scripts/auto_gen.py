#!/usr/bin/env python3
"""
Scrypto LLM Code Generation Automation

This script demonstrates automated generation of Scrypto smart contracts using LLMs.
It includes retry logic, compilation testing, and result tracking.
"""

import os
import re
import json
import subprocess
import datetime
from typing import Dict, List, Optional, Tuple
import google.generativeai as genai
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

class ScryptoLLMGenerator:
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the generator with Gemini API configuration."""
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("Gemini API key required. Set GEMINI_API_KEY environment variable.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.results = {
            "timestamp": datetime.datetime.now().isoformat(),
            "blueprints_tested": 0,
            "pass_count": 0,
            "retry_count": 0,
            "fail_count": 0,
            "details": []
        }
        
        # Ensure output directory exists
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_blueprint(self, prompt: str, model: str = "gemini-2.0-flash") -> str:
        """Generate Scrypto blueprint code using Gemini API."""
        system_prompt = """You are an expert Scrypto developer. Generate clean, compilable Scrypto smart contract code.

Rules:
1. Always include proper imports: use scrypto::prelude::*;
2. Use #[blueprint] attribute for modules
3. Include proper instantiation methods that return ComponentAddress
4. Add comprehensive tests using scrypto_unit and transaction crates
5. Follow Scrypto v1.0.1 syntax and patterns
6. Ensure all code is complete and ready to compile

Return ONLY the Rust code, no explanations or markdown formatting."""
        
        try:
            full_prompt = f"{system_prompt}\n\nUser Request: {prompt}"
            response = self.model.generate_content(full_prompt)
            
            return response.text.strip()
        except Exception as e:
            print(f"Error generating code: {e}")
            return ""
    
    def extract_rust_code(self, content: str) -> str:
        """Extract Rust code from LLM response, removing markdown formatting."""
        # Remove markdown code blocks
        content = re.sub(r'```rust\n?', '', content)
        content = re.sub(r'```\n?', '', content)
        
        # Clean up any extra whitespace
        content = content.strip()
        
        return content
    
    def save_blueprint(self, code: str, filename: str) -> str:
        """Save blueprint code to file."""
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        
        return str(filepath)
    
    def run_cargo_test(self, blueprint_file: str) -> Tuple[bool, str, str]:
        """Run cargo scrypto test and return success status, stdout, stderr."""
        try:
            # Check if cargo is available
            try:
                subprocess.run(["cargo", "--version"], capture_output=True, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                return False, "", "Cargo not found. Install Rust toolchain first."
            
            # First, try to compile
            compile_process = subprocess.run(
                ["cargo", "check"],
                capture_output=True,
                text=True,
                cwd=".",
                timeout=120
            )
            
            if compile_process.returncode != 0:
                return False, compile_process.stdout, compile_process.stderr
            
            # If compilation succeeds, run tests
            test_process = subprocess.run(
                ["cargo", "test"],
                capture_output=True,
                text=True,
                cwd=".",
                timeout=180
            )
            
            success = test_process.returncode == 0
            return success, test_process.stdout, test_process.stderr
            
        except subprocess.TimeoutExpired:
            return False, "", "Test execution timed out"
        except Exception as e:
            return False, "", f"Error running tests: {str(e)}"
    
    def retry_with_error(self, original_prompt: str, error_message: str) -> str:
        """Retry code generation with error feedback."""
        retry_prompt = f"""The previous code failed to compile with this error:

{error_message}

Please fix the code and provide a corrected version that compiles successfully.

Original prompt: {original_prompt}"""
        
        return self.generate_blueprint(retry_prompt)
    
    def test_blueprint_generation(self, prompt: str, max_retries: int = 1, demo_mode: bool = False) -> Dict:
        """Test blueprint generation with retry logic."""
        self.results["blueprints_tested"] += 1
        
        result = {
            "prompt": prompt,
            "attempts": 0,
            "success": False,
            "final_code": "",
            "errors": [],
            "test_output": "",
            "demo_mode": demo_mode
        }
        
        code = ""
        for attempt in range(max_retries + 1):
            result["attempts"] += 1
            
            if attempt == 0:
                print(f"Generating blueprint for: {prompt[:50]}...")
                code = self.generate_blueprint(prompt)
            else:
                print(f"Retry attempt {attempt} with error feedback...")
                self.results["retry_count"] += 1
                previous_error = result["errors"][-1] if result["errors"] else "Unknown error"
                code = self.retry_with_error(prompt, previous_error)
            
            if not code:
                result["errors"].append("Failed to generate code from LLM")
                continue
            
            # Extract and clean the code
            clean_code = self.extract_rust_code(code)
            result["final_code"] = clean_code
            
            # Save to file
            filename = f"generated_{self.results['blueprints_tested']}_attempt_{attempt + 1}.rs"
            filepath = self.save_blueprint(clean_code, filename)
            print(f"Saved blueprint to: {filepath}")
            
            # In demo mode, skip compilation and assume success if code looks valid
            if demo_mode:
                if "use scrypto::prelude::*;" in clean_code and "#[blueprint]" in clean_code:
                    print("✅ Demo mode: Blueprint generated successfully!")
                    result["success"] = True
                    result["test_output"] = "Demo mode: Compilation skipped - code looks valid"
                    self.results["pass_count"] += 1
                    break
                else:
                    error_msg = "Demo mode: Generated code doesn't contain required Scrypto patterns"
                    result["errors"].append(error_msg)
                    print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
            else:
                # Update lib.rs to include the new module
                self.update_lib_rs(filename)
                
                # Test compilation and execution
                success, stdout, stderr = self.run_cargo_test(filepath)
                
                if success:
                    print("✅ Blueprint compiled and tests passed!")
                    result["success"] = True
                    result["test_output"] = stdout
                    self.results["pass_count"] += 1
                    break
                else:
                    error_msg = f"Compilation/test error:\nSTDOUT: {stdout}\nSTDERR: {stderr}"
                    result["errors"].append(error_msg)
                    print(f"❌ Attempt {attempt + 1} failed: {stderr[:200]}...")
        
        if not result["success"]:
            self.results["fail_count"] += 1
        
        self.results["details"].append(result)
        return result
    
    def update_lib_rs(self, blueprint_filename: str):
        """Update lib.rs to include the new blueprint module."""
        lib_path = Path("src/lib.rs")
        module_name = blueprint_filename.replace(".rs", "").replace("-", "_")
        
        # Read current lib.rs content
        if lib_path.exists():
            with open(lib_path, 'r') as f:
                content = f.read()
        else:
            content = "use scrypto::prelude::*;\n\n"
        
        # Add module declaration if not already present
        module_line = f"pub mod {module_name};"
        if module_line not in content:
            content += f"\n{module_line}\n"
        
        with open(lib_path, 'w') as f:
            f.write(content)
    
    def save_results(self, filename: str = "results.json"):
        """Save test results to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to {filename}")
    
    def print_summary(self):
        """Print a summary of test results."""
        print("\n" + "="*50)
        print("SCRYPTO LLM GENERATION SUMMARY")
        print("="*50)
        print(f"Blueprints tested: {self.results['blueprints_tested']}")
        print(f"Successful generations: {self.results['pass_count']}")
        print(f"Failed generations: {self.results['fail_count']}")
        print(f"Retries needed: {self.results['retry_count']}")
        print(f"Success rate: {self.results['pass_count']/self.results['blueprints_tested']*100:.1f}%")
        print("="*50)


def main():
    """Main execution function."""
    # Test prompts for demonstration
    test_prompts = [
        "Write a trivial Scrypto blueprint called HelloWorld that stores a greeting string and has methods to get and set the greeting.",
        
        "Create an admin-controlled NFT blueprint in Scrypto. The blueprint should allow an admin to mint NFTs, and users should be able to transfer them. Include proper access controls.",
        
        "Build a simple token blueprint in Scrypto that implements basic token functionality: create tokens, transfer tokens, and check balance."
    ]
    
    try:
        # Initialize the generator
        generator = ScryptoLLMGenerator()
        
        # Check if Cargo is available for compilation
        demo_mode = False
        try:
            subprocess.run(["cargo", "--version"], capture_output=True, check=True)
            print("✅ Cargo detected - Full compilation mode enabled")
        except (subprocess.CalledProcessError, FileNotFoundError):
            demo_mode = True
            print("⚠️  Cargo not found - Running in demo mode (code generation only)")
            print("   Install Rust toolchain for full compilation testing")
        
        # Test each prompt
        for i, prompt in enumerate(test_prompts, 1):
            print(f"\n{'='*60}")
            print(f"TEST {i}: {prompt[:50]}...")
            print('='*60)
            
            result = generator.test_blueprint_generation(prompt, max_retries=1, demo_mode=demo_mode)
            
            if result["success"]:
                print(f"✅ Test {i} PASSED")
            else:
                print(f"❌ Test {i} FAILED")
        
        # Save results and print summary
        generator.save_results()
        generator.print_summary()
        
        if demo_mode:
            print("\n" + "="*50)
            print("DEMO MODE SUMMARY")
            print("="*50)
            print("✅ LLM code generation working")
            print("⚠️  Scrypto compilation skipped")
            print("📋 To enable full testing:")
            print("   1. Install Rust: https://rustup.rs/")
            print("   2. Install Scrypto: cargo install radix-scrypto-cli")
            print("   3. Re-run: python scripts/auto_gen.py")
        
        # Return success if at least one blueprint passed
        return generator.results["pass_count"] > 0
        
    except Exception as e:
        print(f"Error in main execution: {e}")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)