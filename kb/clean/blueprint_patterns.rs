// Clean Scrypto Blueprint Patterns

// Basic Blueprint Structure
use scrypto::prelude::*;

#[blueprint]
mod hello_world {
    struct HelloWorld {
        sample_value: String,
    }

    impl HelloWorld {
        pub fn instantiate_hello_world() -> ComponentAddress {
            Self {
                sample_value: "Hello, Radix!".to_string(),
            }
            .instantiate()
            .globalize()
        }

        pub fn get_hello_message(&self) -> String {
            self.sample_value.clone()
        }
    }
}

// Testing Pattern
#[test]
fn test_hello_world() {
    let mut test_runner = TestRunner::builder().build();
    let package_address = test_runner.compile_and_publish(this_package!());
    
    let manifest = ManifestBuilder::new()
        .call_function(package_address, "HelloWorld", "instantiate_hello_world", manifest_args!())
        .build();
    
    let receipt = test_runner.execute_manifest_ignoring_fee(manifest, vec![]);
    receipt.expect_commit_success();
}