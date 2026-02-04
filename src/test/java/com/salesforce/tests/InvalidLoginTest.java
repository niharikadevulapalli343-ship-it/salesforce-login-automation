package com.salesforce.tests;

import com.salesforce.pages.LoginPage;
import io.github.bonigarcia.wdm.WebDriverManager;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.testng.Assert;
import org.testng.annotations.*;
import java.time.Duration;

public class InvalidLoginTest {
    private WebDriver driver;
    private LoginPage loginPage;

    @BeforeTest
    public void setUp() {
        try {
            WebDriverManager.chromedriver().setup();
            ChromeOptions options = new ChromeOptions();
            options.addArguments("--start-maximized");
            options.addArguments("--disable-notifications");
            driver = new ChromeDriver(options);
            driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
            driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(30));
            loginPage = new LoginPage(driver);
        } catch (Exception e) {
            throw new RuntimeException("Failed to initialize browser: " + e.getMessage());
        }
    }

    @Test(priority = 1, description = "Verify login fails with invalid credentials")
    public void verifyInvalidLoginError() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.performLogin("invaliduser@test.com", "WrongPassword123");
            boolean isErrorDisplayed = loginPage.isErrorMessageDisplayed();
            String errorText = loginPage.getErrorMessageText();
            Assert.assertTrue(isErrorDisplayed, "Error message should be displayed for invalid credentials");
            Assert.assertTrue(errorText.contains("Your login attempt has failed") || 
                             errorText.contains("username and password") ||
                             errorText.contains("incorrect"),
                             "Error message should indicate login failure");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 2, description = "Verify login fails with empty username")
    public void verifyEmptyUsernameError() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.enterUsername("");
            loginPage.enterPassword("somePassword");
            loginPage.clickLoginButton();
            boolean isOnLoginPage = loginPage.isLoginPageDisplayed();
            Assert.assertTrue(isOnLoginPage, "User should remain on login page with empty username");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 3, description = "Verify login fails with empty password")
    public void verifyEmptyPasswordError() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.enterUsername("testuser@salesforce.com");
            loginPage.enterPassword("");
            loginPage.clickLoginButton();
            boolean isErrorDisplayed = loginPage.isErrorMessageDisplayed();
            Assert.assertTrue(isErrorDisplayed, "Error message should be displayed for empty password");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 4, description = "Verify login fails with both fields empty")
    public void verifyBothFieldsEmpty() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.enterUsername("");
            loginPage.enterPassword("");
            loginPage.clickLoginButton();
            boolean isOnLoginPage = loginPage.isLoginPageDisplayed();
            Assert.assertTrue(isOnLoginPage, "User should remain on login page when both fields are empty");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 5, description = "Verify login fails with special characters in username")
    public void verifySpecialCharactersUsername() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.performLogin("!@#$%^&*()_+", "password123");
            boolean isErrorDisplayed = loginPage.isErrorMessageDisplayed();
            Assert.assertTrue(isErrorDisplayed || loginPage.isLoginPageDisplayed(), 
                             "Error should be displayed or user should remain on login page");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 6, description = "Verify login fails with SQL injection attempt")
    public void verifySQLInjectionAttempt() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.performLogin("' OR '1'='1", "' OR '1'='1");
            boolean isErrorDisplayed = loginPage.isErrorMessageDisplayed();
            String currentUrl = loginPage.getCurrentUrl();
            Assert.assertTrue(isErrorDisplayed || currentUrl.contains("login"),
                             "SQL injection should not bypass login");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 7, description = "Verify login fails with long username exceeding max length")
    public void verifyLongUsername() {
        try {
            loginPage.navigateToLoginPage();
            String longUsername = "a".repeat(256) + "@test.com";
            loginPage.performLogin(longUsername, "password123");
            boolean isErrorDisplayed = loginPage.isErrorMessageDisplayed();
            Assert.assertTrue(isErrorDisplayed || loginPage.isLoginPageDisplayed(),
                             "Error should be displayed for excessively long username");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 8, description = "Verify error message persists on page refresh")
    public void verifyErrorMessagePersistsOnRefresh() {
        try {
            loginPage.navigateToLoginPage();
            loginPage.performLogin("invaliduser@test.com", "WrongPassword");
            boolean initialError = loginPage.isErrorMessageDisplayed();
            Assert.assertTrue(initialError, "Error should be displayed initially");
            driver.navigate().refresh();
            loginPage = new LoginPage(driver);
            boolean errorAfterRefresh = loginPage.isErrorMessageDisplayed();
            Assert.assertTrue(errorAfterRefresh, "Error message should persist after refresh for security");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @AfterTest
    public void tearDown() {
        try {
            if (driver != null) {
                driver.quit();
            }
        } catch (Exception e) {
            System.err.println("Error during teardown: " + e.getMessage());
        }
    }
}
